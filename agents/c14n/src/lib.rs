//! `sha256-c14n-v1`: the canonical form and digest of an FxTS document.
//!
//! Forge defines the form (`forge-core/docs/fxts/sha256-c14n-v1.md`) and holds two readers to
//! it, one in Python and one in Go. This is a third, for temperOS's governance agent. It is held
//! to Forge's vectors at the commit in `contracts/forge.pin`, and, where the vectors are silent,
//! to Forge's own Python reader at that commit (ADR-050).
//!
//! [`read`] takes bytes and gives either a [`Document`], with its canonical bytes, digest and
//! spec hash, or a [`Refused`] naming one [`Cause`]: the one the definition's §3.4 names.
//!
//! It reads the text once, from left to right, with no JSON library and no floating point.
//! Reading and writing keep stacks of their own, so neither recurses. A number keeps the text it
//! was written in, and a decimal's canonical form is a rule on that text. The reader knows
//! nothing of what a document holds: whether a recorded hash is the right one is a verifier's
//! question, and there is no verifier here.

use std::collections::HashSet;
use std::fmt;

use sha2::{Digest as _, Sha256};

/// The largest document read, in bytes (§2).
pub const MAX_BYTES: usize = 262_144;
/// The most objects and arrays open at once; the top-level object counts as one (§2).
pub const MAX_DEPTH: usize = 32;
/// The most digits in an integer (§2).
pub const MAX_INTEGER_DIGITS: usize = 15;
/// The most significant digits in a decimal (§2).
pub const MAX_SIGNIFICANT_DIGITS: usize = 15;
/// The smallest magnitude of a decimal that is not 0 (§2).
pub const SMALLEST_DECIMAL: &str = "0.0001";
/// Every decimal is below this magnitude (§2).
pub const DECIMALS_BELOW: &str = "10000000000000000";

/// The most digits in a decimal's integer part: one fewer than [`DECIMALS_BELOW`] has.
const MAX_WHOLE_DIGITS: usize = DECIMALS_BELOW.len() - 1;
/// A decimal whose integer part is 0 and whose fraction begins with this many zeros is below
/// [`SMALLEST_DECIMAL`].
const ZEROS_BELOW_SMALLEST: usize = SMALLEST_DECIMAL.len() - 2;

/// Why a document is refused: one of the fifteen reading causes of Forge's governed list
/// `c14n-refusals`, in the list's order. The list's other four causes are a verifier's.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Cause {
    /// More than [`MAX_BYTES`] bytes.
    DocumentTooLarge,
    /// The bytes begin with a UTF-8 byte-order mark.
    ByteOrderMark,
    /// The bytes are not well-formed UTF-8.
    NotUtf8,
    /// Not one JSON text, as the definition restricts it.
    NotJson,
    /// The document is not a JSON object.
    TopLevelNotObject,
    /// More than [`MAX_DEPTH`] objects and arrays open at once.
    TooDeep,
    /// A `\u` surrogate escape without its partner.
    LoneSurrogate,
    /// A key holding a character above U+007F.
    KeyNotAscii,
    /// A key equal, after unescaping, to an earlier key of the same object.
    DuplicateKey,
    /// `NaN`, `Infinity` or `-Infinity`.
    NonNumber,
    /// A number written with an exponent.
    NumberHasExponent,
    /// A zero written with a minus sign.
    NegativeZero,
    /// An integer of more than [`MAX_INTEGER_DIGITS`] digits.
    IntegerTooLong,
    /// A decimal of more than [`MAX_SIGNIFICANT_DIGITS`] significant digits.
    DecimalTooLong,
    /// A decimal that is not 0 and not of a magnitude from [`SMALLEST_DECIMAL`] up to
    /// [`DECIMALS_BELOW`].
    NumberOutOfRange,
}

impl Cause {
    /// Every cause, in the governed list's order.
    pub const ALL: [Cause; 15] = [
        Cause::DocumentTooLarge,
        Cause::ByteOrderMark,
        Cause::NotUtf8,
        Cause::NotJson,
        Cause::TopLevelNotObject,
        Cause::TooDeep,
        Cause::LoneSurrogate,
        Cause::KeyNotAscii,
        Cause::DuplicateKey,
        Cause::NonNumber,
        Cause::NumberHasExponent,
        Cause::NegativeZero,
        Cause::IntegerTooLong,
        Cause::DecimalTooLong,
        Cause::NumberOutOfRange,
    ];

    /// The cause's code in the governed list `c14n-refusals`.
    pub const fn code(self) -> &'static str {
        match self {
            Cause::DocumentTooLarge => "document-too-large",
            Cause::ByteOrderMark => "byte-order-mark",
            Cause::NotUtf8 => "not-utf8",
            Cause::NotJson => "not-json",
            Cause::TopLevelNotObject => "top-level-not-object",
            Cause::TooDeep => "too-deep",
            Cause::LoneSurrogate => "lone-surrogate",
            Cause::KeyNotAscii => "key-not-ascii",
            Cause::DuplicateKey => "duplicate-key",
            Cause::NonNumber => "non-number",
            Cause::NumberHasExponent => "number-has-exponent",
            Cause::NegativeZero => "negative-zero",
            Cause::IntegerTooLong => "integer-too-long",
            Cause::DecimalTooLong => "decimal-too-long",
            Cause::NumberOutOfRange => "number-out-of-range",
        }
    }
}

impl fmt::Display for Cause {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.code())
    }
}

/// A document the form does not read: its cause, and the byte offset of the place §3.4 gives
/// it. The offset helps whoever reads the refusal; it is not part of the form.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Refused {
    cause: Cause,
    offset: usize,
}

impl Refused {
    /// Why the document is refused.
    pub fn cause(&self) -> Cause {
        self.cause
    }

    /// Where, in bytes from the start: 0 for a cause found before parsing, the first byte that
    /// is not UTF-8 for [`Cause::NotUtf8`].
    pub fn offset(&self) -> usize {
        self.offset
    }
}

impl fmt::Display for Refused {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} at byte {}", self.cause, self.offset)
    }
}

impl std::error::Error for Refused {}

/// A document as the form read it. Only [`read`] makes one.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Document {
    canonical: Vec<u8>,
    digest: String,
    spec_hash: String,
}

impl Document {
    /// The canonical bytes (§4): ASCII only, no white space, keys in byte order.
    pub fn canonical(&self) -> &[u8] {
        &self.canonical
    }

    /// The SHA-256 of the canonical bytes, as 64 lower-case hex characters (§5).
    pub fn digest(&self) -> &str {
        &self.digest
    }

    /// The digest of the document with its top-level member `integrity` left out, whatever its
    /// value (§6). A document with no such member has the spec hash of its digest.
    pub fn spec_hash(&self) -> &str {
        &self.spec_hash
    }
}

/// Reads a document, or refuses it with the one cause the definition's §3.4 names.
pub fn read(data: &[u8]) -> Result<Document, Refused> {
    read_with(data, &Rules::FORM)
}

/// The form's rules as one value, so a test can run the reader with one rule broken and see the
/// tests catch it (`tests::faults`). Outside tests [`Rules::FORM`] is the only value.
#[derive(Clone, Copy, Debug)]
struct Rules {
    max_bytes: usize,
    max_depth: usize,
    max_integer_digits: usize,
    max_significant_digits: usize,
    #[cfg(test)]
    broken: Option<Break>,
}

impl Rules {
    const FORM: Rules = Rules {
        max_bytes: MAX_BYTES,
        max_depth: MAX_DEPTH,
        max_integer_digits: MAX_INTEGER_DIGITS,
        max_significant_digits: MAX_SIGNIFICANT_DIGITS,
        #[cfg(test)]
        broken: None,
    };

    /// Whether a test broke this rule. Never, outside tests.
    fn breaks(&self, rule: Break) -> bool {
        #[cfg(test)]
        {
            self.broken == Some(rule)
        }
        #[cfg(not(test))]
        {
            let _ = rule;
            false
        }
    }
}

/// A rule a test can break, to show the tests catch a reader that breaks it.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Break {
    /// A byte-order mark is not refused.
    ByteOrderMarkRead,
    /// Bytes that are not UTF-8 are read, each bad sequence as U+FFFD.
    Utf8Unchecked,
    /// A form feed counts as white space.
    FormFeedIsWhiteSpace,
    /// Any value is read at the top level.
    TopLevelUnchecked,
    /// A lone surrogate is read as U+FFFD.
    LoneSurrogateRead,
    /// A key that is not ASCII is read.
    KeyNotAsciiRead,
    /// A key that is not ASCII is refused at its first such character, before the rest of the
    /// key is read.
    KeyNotAsciiEarly,
    /// A key written twice keeps its last value.
    DuplicateKeyRead,
    /// `NaN`, `Infinity` and `-Infinity` are read and written as they are.
    NonNumberRead,
    /// A number with an exponent is read and written as it is.
    ExponentRead,
    /// A zero with a minus sign is read.
    NegativeZeroRead,
    /// Decimals down to 0.00001 are read.
    RangeTooWide,
    /// Members are written in the order they were read.
    KeysInReadOrder,
    /// The spec hash keeps the member `integrity`.
    IntegrityHashed,
}

fn read_with(data: &[u8], rules: &Rules) -> Result<Document, Refused> {
    if data.len() > rules.max_bytes {
        return Err(refusal(Cause::DocumentTooLarge, 0));
    }
    if data.starts_with(b"\xEF\xBB\xBF") && !rules.breaks(Break::ByteOrderMarkRead) {
        return Err(refusal(Cause::ByteOrderMark, 0));
    }
    let lossy;
    let text = match std::str::from_utf8(data) {
        Ok(text) => text,
        Err(_) if rules.breaks(Break::Utf8Unchecked) => {
            lossy = String::from_utf8_lossy(data).into_owned();
            lossy.as_str()
        }
        Err(error) => return Err(refusal(Cause::NotUtf8, error.valid_up_to())),
    };
    let tree = Parser {
        src: text,
        text: text.as_bytes(),
        at: 0,
        rules,
    }
    .document()?;
    let canonical = write(&tree, rules, None);
    let digest = sha256_hex(&canonical);
    let spec_hash = match &tree {
        Node::Object(members)
            if !rules.breaks(Break::IntegrityHashed)
                && members.iter().any(|(key, _)| key == "integrity") =>
        {
            sha256_hex(&write(&tree, rules, Some("integrity")))
        }
        _ => digest.clone(),
    };
    Ok(Document {
        canonical,
        digest,
        spec_hash,
    })
}

fn refusal(cause: Cause, offset: usize) -> Refused {
    Refused { cause, offset }
}

/// One value as read.
#[derive(Debug)]
enum Node {
    Object(Vec<(String, Node)>),
    Array(Vec<Node>),
    /// A string, unescaped.
    Text(String),
    /// An integer, a decimal or a literal, in its canonical text.
    Scalar(String),
}

/// An object being read: its members so far, its keys, and the key whose value is due.
#[derive(Default)]
struct OpenObject {
    members: Vec<(String, Node)>,
    keys: HashSet<String>,
    key: String,
}

/// A container being read.
enum Open {
    Object(OpenObject),
    Array(Vec<Node>),
}

impl Open {
    fn closing(&self) -> u8 {
        match self {
            Open::Object(_) => b'}',
            Open::Array(_) => b']',
        }
    }

    fn push(&mut self, value: Node) {
        match self {
            Open::Object(object) => {
                let key = std::mem::take(&mut object.key);
                object.members.push((key, value));
            }
            Open::Array(items) => items.push(value),
        }
    }

    fn close(self) -> Node {
        match self {
            Open::Object(object) => Node::Object(object.members),
            Open::Array(items) => Node::Array(items),
        }
    }
}

struct Parser<'a> {
    /// The document as text; `text` is the same, as bytes. Every slice of `src` starts and ends
    /// at an ASCII byte or at an end, so it is whole characters.
    src: &'a str,
    text: &'a [u8],
    at: usize,
    rules: &'a Rules,
}

impl Parser<'_> {
    fn refuse<T>(&self, cause: Cause, offset: usize) -> Result<T, Refused> {
        Err(refusal(cause, offset))
    }

    fn peek(&self) -> Option<u8> {
        self.text.get(self.at).copied()
    }

    fn skip_white(&mut self) {
        while let Some(byte) = self.peek() {
            let white = matches!(byte, b' ' | b'\t' | b'\n' | b'\r')
                || (byte == 0x0C && self.rules.breaks(Break::FormFeedIsWhiteSpace));
            if !white {
                return;
            }
            self.at += 1;
        }
    }

    fn document(mut self) -> Result<Node, Refused> {
        self.skip_white();
        match self.peek() {
            None => return self.refuse(Cause::NotJson, self.at),
            Some(b'{') => {}
            Some(_) if self.rules.breaks(Break::TopLevelUnchecked) => {}
            Some(_) => return self.refuse(Cause::TopLevelNotObject, self.at),
        }
        let tree = self.value()?;
        self.skip_white();
        if self.at != self.text.len() {
            return self.refuse(Cause::NotJson, self.at);
        }
        Ok(tree)
    }

    /// Reads the value that starts here, containers included, with a stack of its own.
    fn value(&mut self) -> Result<Node, Refused> {
        let mut open: Vec<Open> = Vec::new();
        loop {
            self.skip_white();
            let Some(byte) = self.peek() else {
                return self.refuse(Cause::NotJson, self.at);
            };
            let mut done = if byte == b'{' || byte == b'[' {
                if open.len() >= self.rules.max_depth {
                    return self.refuse(Cause::TooDeep, self.at);
                }
                self.at += 1;
                let mut container = if byte == b'{' {
                    Open::Object(OpenObject::default())
                } else {
                    Open::Array(Vec::new())
                };
                self.skip_white();
                if self.peek() == Some(container.closing()) {
                    self.at += 1;
                    container.close()
                } else {
                    if let Open::Object(object) = &mut container {
                        self.key(object)?;
                    }
                    open.push(container);
                    continue;
                }
            } else {
                self.scalar()?
            };
            // Put the finished value into its container, and close every container it ends.
            loop {
                let Some(mut container) = open.pop() else {
                    return Ok(done);
                };
                container.push(done);
                self.skip_white();
                match self.peek() {
                    Some(b',') => {
                        self.at += 1;
                        if let Open::Object(object) = &mut container {
                            self.key(object)?;
                        }
                        open.push(container);
                        break;
                    }
                    Some(byte) if byte == container.closing() => {
                        self.at += 1;
                        done = container.close();
                    }
                    _ => return self.refuse(Cause::NotJson, self.at),
                }
            }
        }
    }

    /// Reads a key and its colon.
    fn key(&mut self, object: &mut OpenObject) -> Result<(), Refused> {
        self.skip_white();
        if self.peek() != Some(b'"') {
            return self.refuse(Cause::NotJson, self.at);
        }
        let place = self.at;
        let name = self.string(Some(place))?;
        if !name.is_ascii() && !self.rules.breaks(Break::KeyNotAsciiRead) {
            return self.refuse(Cause::KeyNotAscii, place);
        }
        if !object.keys.insert(name.clone()) {
            if !self.rules.breaks(Break::DuplicateKeyRead) {
                return self.refuse(Cause::DuplicateKey, place);
            }
            object.members.retain(|(key, _)| *key != name);
        }
        object.key = name;
        self.skip_white();
        if self.peek() != Some(b':') {
            return self.refuse(Cause::NotJson, self.at);
        }
        self.at += 1;
        Ok(())
    }

    /// Reads the string whose opening quote is here, unescaped. `key_at` is the place of a key's
    /// opening quote, when the string is a key.
    fn string(&mut self, key_at: Option<usize>) -> Result<String, Refused> {
        let mut out = String::new();
        self.at += 1;
        loop {
            let start = self.at;
            while let Some(byte) = self.peek() {
                if byte == b'"' || byte == b'\\' || byte < 0x20 {
                    break;
                }
                if byte >= 0x80
                    && let Some(place) = key_at
                    && self.rules.breaks(Break::KeyNotAsciiEarly)
                {
                    return self.refuse(Cause::KeyNotAscii, place);
                }
                self.at += 1;
            }
            out.push_str(&self.src[start..self.at]);
            match self.peek() {
                None => return self.refuse(Cause::NotJson, self.at),
                Some(b'"') => {
                    self.at += 1;
                    return Ok(out);
                }
                Some(b'\\') => {}
                Some(_) => return self.refuse(Cause::NotJson, self.at), // a raw character below U+0020
            }
            let place = self.at;
            let Some(&letter) = self.text.get(self.at + 1) else {
                return self.refuse(Cause::NotJson, self.at);
            };
            let short = match letter {
                b'"' => Some('"'),
                b'\\' => Some('\\'),
                b'/' => Some('/'),
                b'b' => Some('\u{8}'),
                b'f' => Some('\u{c}'),
                b'n' => Some('\n'),
                b'r' => Some('\r'),
                b't' => Some('\t'),
                _ => None,
            };
            if let Some(character) = short {
                out.push(character);
                self.at += 2;
                continue;
            }
            let escaped = if letter == b'u' {
                self.hex4(self.at + 2)
            } else {
                None
            };
            let Some(mut code) = escaped else {
                return self.refuse(Cause::NotJson, self.at);
            };
            self.at += 6;
            if (0xDC00..=0xDFFF).contains(&code) {
                if !self.rules.breaks(Break::LoneSurrogateRead) {
                    return self.refuse(Cause::LoneSurrogate, place);
                }
                code = 0xFFFD;
            } else if (0xD800..=0xDBFF).contains(&code) {
                let low = if self.text[self.at..].starts_with(b"\\u") {
                    self.hex4(self.at + 2)
                } else {
                    None
                };
                match low {
                    Some(low) if (0xDC00..=0xDFFF).contains(&low) => {
                        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00);
                        self.at += 6;
                    }
                    _ if self.rules.breaks(Break::LoneSurrogateRead) => code = 0xFFFD,
                    _ => return self.refuse(Cause::LoneSurrogate, place),
                }
            }
            // Every surrogate was paired or refused above, so `code` is a scalar value.
            let Some(character) = char::from_u32(code) else {
                return self.refuse(Cause::LoneSurrogate, place);
            };
            out.push(character);
        }
    }

    fn hex4(&self, start: usize) -> Option<u32> {
        let digits = self.text.get(start..start + 4)?;
        digits.iter().try_fold(0, |code, &digit| {
            let value = char::from(digit).to_digit(16)?;
            Some((code << 4) | value)
        })
    }

    fn scalar(&mut self) -> Result<Node, Refused> {
        let rest = &self.text[self.at..];
        let Some(&first) = rest.first() else {
            return self.refuse(Cause::NotJson, self.at);
        };
        if first == b'"' {
            return Ok(Node::Text(self.string(None)?));
        }
        for word in ["true", "false", "null"] {
            if rest.starts_with(word.as_bytes()) {
                self.at += word.len();
                return Ok(Node::Scalar(word.to_owned()));
            }
        }
        for word in ["NaN", "Infinity", "-Infinity"] {
            if rest.starts_with(word.as_bytes()) {
                if self.rules.breaks(Break::NonNumberRead) {
                    self.at += word.len();
                    return Ok(Node::Scalar(word.to_owned()));
                }
                return self.refuse(Cause::NonNumber, self.at);
            }
        }
        if first == b'-' || first.is_ascii_digit() {
            return self.number();
        }
        self.refuse(Cause::NotJson, self.at)
    }

    fn digits(&self, mut at: usize) -> usize {
        while self.text.get(at).is_some_and(u8::is_ascii_digit) {
            at += 1;
        }
        at
    }

    /// Reads the number that starts here, checked in §3.4's order for one number.
    fn number(&mut self) -> Result<Node, Refused> {
        let start = self.at;
        let negative = self.text[start] == b'-';
        let digits_start = start + usize::from(negative);
        let mut at = digits_start;
        match self.text.get(at) {
            Some(b'0') => at += 1,
            Some(b'1'..=b'9') => at = self.digits(at + 1),
            _ => return self.refuse(Cause::NotJson, at),
        }
        let whole = &self.src[digits_start..at];
        let mut fraction = None;
        if self.text.get(at) == Some(&b'.') {
            let end = self.digits(at + 1);
            if end == at + 1 {
                return self.refuse(Cause::NotJson, end);
            }
            fraction = Some(&self.src[at + 1..end]);
            at = end;
        }
        let mut exponent = false;
        if matches!(self.text.get(at), Some(b'e' | b'E')) {
            at += 1;
            if matches!(self.text.get(at), Some(b'+' | b'-')) {
                at += 1;
            }
            let end = self.digits(at);
            if end == at {
                return self.refuse(Cause::NotJson, end);
            }
            at = end;
            exponent = true;
        }
        self.at = at;
        let written = &self.src[start..at];
        if exponent {
            if self.rules.breaks(Break::ExponentRead) {
                return Ok(Node::Scalar(written.to_owned()));
            }
            return self.refuse(Cause::NumberHasExponent, start);
        }
        let all_zero = whole
            .bytes()
            .chain(fraction.unwrap_or("").bytes())
            .all(|digit| digit == b'0');
        if negative && all_zero && !self.rules.breaks(Break::NegativeZeroRead) {
            return self.refuse(Cause::NegativeZero, start);
        }
        let Some(fraction) = fraction else {
            if whole.len() > self.rules.max_integer_digits {
                return self.refuse(Cause::IntegerTooLong, start);
            }
            return Ok(Node::Scalar(written.to_owned()));
        };
        let digits = format!("{whole}{fraction}");
        let significant = digits.trim_matches('0');
        if significant.len() > self.rules.max_significant_digits {
            return self.refuse(Cause::DecimalTooLong, start);
        }
        let zeros = ZEROS_BELOW_SMALLEST + usize::from(self.rules.breaks(Break::RangeTooWide));
        let too_large = whole.len() > MAX_WHOLE_DIGITS;
        let too_small =
            whole == "0" && fraction.bytes().take_while(|&d| d == b'0').count() >= zeros;
        if !significant.is_empty() && (too_large || too_small) {
            return self.refuse(Cause::NumberOutOfRange, start);
        }
        let trimmed = match fraction.trim_end_matches('0') {
            "" => "0",
            kept => kept,
        };
        let sign = if negative { "-" } else { "" };
        Ok(Node::Scalar(format!("{sign}{whole}.{trimmed}")))
    }
}

/// A part of the canonical bytes still to be written.
enum Piece<'a> {
    Raw(&'static str),
    Key(&'a str),
    Value(&'a Node),
}

/// Writes a tree's canonical bytes (§4), with a stack of its own. `omit` names a member of the
/// top-level object to leave out.
fn write(tree: &Node, rules: &Rules, omit: Option<&str>) -> Vec<u8> {
    let mut out = Vec::new();
    let mut pending = vec![Piece::Value(tree)];
    let mut top = true;
    while let Some(piece) = pending.pop() {
        match piece {
            Piece::Raw(text) => out.extend_from_slice(text.as_bytes()),
            Piece::Key(key) => {
                out.push(b'"');
                escape(key, &mut out);
                out.extend_from_slice(b"\":");
            }
            Piece::Value(Node::Object(members)) => {
                let mut members: Vec<&(String, Node)> = members
                    .iter()
                    .filter(|(key, _)| !(top && omit == Some(key.as_str())))
                    .collect();
                if !rules.breaks(Break::KeysInReadOrder) {
                    // Keys are ASCII, so the order of their bytes is the order §4 gives.
                    members.sort_by(|a, b| a.0.cmp(&b.0));
                }
                out.push(b'{');
                pending.push(Piece::Raw("}"));
                for (index, (key, value)) in members.into_iter().enumerate().rev() {
                    pending.push(Piece::Value(value));
                    pending.push(Piece::Key(key));
                    if index > 0 {
                        pending.push(Piece::Raw(","));
                    }
                }
            }
            Piece::Value(Node::Array(items)) => {
                out.push(b'[');
                pending.push(Piece::Raw("]"));
                for (index, item) in items.iter().enumerate().rev() {
                    pending.push(Piece::Value(item));
                    if index > 0 {
                        pending.push(Piece::Raw(","));
                    }
                }
            }
            Piece::Value(Node::Text(text)) => {
                out.push(b'"');
                escape(text, &mut out);
                out.push(b'"');
            }
            Piece::Value(Node::Scalar(text)) => out.extend_from_slice(text.as_bytes()),
        }
        top = false;
    }
    out
}

const HEX: &[u8; 16] = b"0123456789abcdef";

/// Writes a string's characters as §4.1 says, without the quotes.
fn escape(text: &str, out: &mut Vec<u8>) {
    for character in text.chars() {
        match character {
            '"' => out.extend_from_slice(b"\\\""),
            '\\' => out.extend_from_slice(b"\\\\"),
            '\u{8}' => out.extend_from_slice(b"\\b"),
            '\t' => out.extend_from_slice(b"\\t"),
            '\n' => out.extend_from_slice(b"\\n"),
            '\u{c}' => out.extend_from_slice(b"\\f"),
            '\r' => out.extend_from_slice(b"\\r"),
            ' '..='~' => out.push(character as u8),
            _ => {
                let code = u32::from(character);
                if code <= 0xFFFF {
                    write_u(code, out);
                } else {
                    let offset = code - 0x10000;
                    write_u(0xD800 + (offset >> 10), out);
                    write_u(0xDC00 + (offset & 0x3FF), out);
                }
            }
        }
    }
}

fn write_u(code: u32, out: &mut Vec<u8>) {
    out.extend_from_slice(b"\\u");
    for shift in [12, 8, 4, 0] {
        out.push(HEX[((code >> shift) & 0xF) as usize]);
    }
}

/// The SHA-256 of the bytes as 64 lower-case hex characters. The one function that names the
/// digest's source: ADR-060 decides the governance agent's.
fn sha256_hex(data: &[u8]) -> String {
    let mut out = String::with_capacity(64);
    for byte in Sha256::digest(data).iter() {
        out.push(char::from(HEX[usize::from(byte >> 4)]));
        out.push(char::from(HEX[usize::from(byte & 0xF)]));
    }
    out
}

#[cfg(test)]
mod tests;
