//! Documents made from a seed, near every rule of the form, about half of them refused.
//!
//! The same seed always gives the same documents, so a run that fails can be run again. A
//! document that ever disagreed with Forge is kept as a file in tests/kept/.

/// xorshift64*: enough for test documents, and the same on every machine.
pub struct Rng(u64);

impl Rng {
    pub fn new(seed: u64) -> Rng {
        Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1)
    }

    fn next(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x >> 12;
        x ^= x << 25;
        x ^= x >> 27;
        self.0 = x;
        x.wrapping_mul(0x2545_F491_4F6C_DD1D)
    }

    pub fn below(&mut self, n: u64) -> u64 {
        self.next() % n
    }

    fn below_usize(&mut self, n: usize) -> usize {
        usize::try_from(self.below(n as u64)).expect("below a usize")
    }

    pub fn one_in(&mut self, n: u64) -> bool {
        self.below(n) == 0
    }

    fn pick<'a, T>(&mut self, items: &'a [T]) -> &'a T {
        &items[self.below_usize(items.len())]
    }

    fn word(&mut self, words: &[&'static str]) -> &'static str {
        words[self.below_usize(words.len())]
    }

    fn digits(&mut self, count: usize, out: &mut String) {
        for _ in 0..count {
            out.push(char::from(
                b'0' + u8::try_from(self.below(10)).expect("a digit"),
            ));
        }
    }
}

pub fn documents(seed: u64, count: usize) -> Vec<Vec<u8>> {
    let mut rng = Rng::new(seed);
    (0..count).map(|_| document(&mut rng)).collect()
}

fn document(rng: &mut Rng) -> Vec<u8> {
    let mut out = String::new();
    if rng.one_in(300) {
        out.push('\u{FEFF}');
    }
    white(rng, &mut out);
    match rng.below(60) {
        0 => value(rng, &mut out, 0),
        1 => {}
        _ => object(rng, &mut out, 1),
    }
    white(rng, &mut out);
    if rng.one_in(1500) {
        // past the size limit, with any fault after the limit's place; after the first brace,
        // which is ASCII, so the padding never splits a character
        let at = out.find('{').map_or(0, |brace| brace + 1);
        out.insert_str(
            at,
            &format!("\"pad\":\"{}\",", "x".repeat(crate::MAX_BYTES)),
        );
    }
    let mut bytes = out.into_bytes();
    if rng.one_in(10) {
        mutate(rng, &mut bytes);
    }
    bytes
}

fn white(rng: &mut Rng, out: &mut String) {
    if !rng.one_in(3) {
        return;
    }
    for _ in 0..=rng.below(2) {
        let odd = rng.one_in(150);
        let space = if odd {
            *rng.pick(&['\u{c}', '\u{b}', '\u{a0}', '\u{2028}'])
        } else {
            *rng.pick(&[' ', '\t', '\n', '\r'])
        };
        out.push(space);
    }
}

fn object(rng: &mut Rng, out: &mut String, depth: usize) {
    out.push('{');
    let members = members(rng, depth);
    for index in 0..members {
        if index > 0 {
            white(rng, out);
            out.push(',');
        }
        white(rng, out);
        key(rng, out);
        white(rng, out);
        out.push(':');
        white(rng, out);
        value(rng, out, depth);
        white(rng, out);
    }
    if members > 0 && rng.one_in(400) {
        out.push(','); // a trailing comma
    }
    out.push('}');
}

fn array(rng: &mut Rng, out: &mut String, depth: usize) {
    out.push('[');
    let items = members(rng, depth);
    for index in 0..items {
        if index > 0 {
            out.push(',');
        }
        white(rng, out);
        value(rng, out, depth);
        white(rng, out);
    }
    out.push(']');
}

fn members(rng: &mut Rng, depth: usize) -> usize {
    let most = if depth < 4 { 6 } else { 3 };
    rng.below_usize(most)
}

/// A value inside a container `depth` deep.
fn value(rng: &mut Rng, out: &mut String, depth: usize) {
    if rng.one_in(250) {
        // a chain of arrays around the limit of nesting
        let chain = 28 + rng.below_usize(8);
        out.push_str(&"[".repeat(chain));
        number(rng, out);
        out.push_str(&"]".repeat(chain));
        return;
    }
    let container = depth < 40 && rng.below(10) < 3;
    if container {
        if rng.one_in(2) {
            object(rng, out, depth + 1);
        } else {
            array(rng, out, depth + 1);
        }
        return;
    }
    match rng.below(10) {
        0..=2 => string(rng, out),
        3..=7 => number(rng, out),
        _ => literal(rng, out),
    }
}

fn key(rng: &mut Rng, out: &mut String) {
    out.push('"');
    match rng.below(40) {
        0..=1 => out.push_str(rng.word(&["integrity", "\\u0069ntegrity", "integrit\\u0079"])),
        2..=4 => {
            let letter = *rng.pick(&['a', 'b', 'c', 'x', '_']);
            let code = u32::from(letter);
            if rng.one_in(2) {
                out.push_str(&format!("\\u{code:04x}"));
            } else {
                out.push_str(&format!("\\u{code:04X}"));
            }
        }
        5 => character(rng, out),
        6 => out.push(*rng.pick(&['é', 'ß', '中', '😀'])),
        7 => out.push_str(rng.word(&[
            "\\u00e9",
            "\\ud83d\\ude00",
            "\\u0001",
            "\\n",
            "\\\"",
            "\\\\",
            "",
        ])),
        _ => {
            for _ in 0..=rng.below(1) {
                out.push(*rng.pick(&['a', 'b', 'c', 'x', '_', 'A', 'Z', '0', '~', ' ']));
            }
        }
    }
    out.push('"');
}

fn string(rng: &mut Rng, out: &mut String) {
    out.push('"');
    for _ in 0..rng.below(8) {
        character(rng, out);
    }
    out.push('"');
}

/// One character of a string, in one of its spellings, now and then one the form refuses.
fn character(rng: &mut Rng, out: &mut String) {
    let roll = rng.below(1000);
    match roll {
        0..=549 => {
            let code = 0x20 + rng.below(0x5F);
            match char::from_u32(u32::try_from(code).expect("ASCII")) {
                Some('"') => out.push_str("\\\""),
                Some('\\') => out.push_str("\\\\"),
                Some(c) => out.push(c),
                None => {}
            }
        }
        550..=599 => {
            out.push_str(rng.word(&["\\\"", "\\\\", "\\/", "\\b", "\\f", "\\n", "\\r", "\\t"]))
        }
        600..=699 => {
            let code = loop {
                let code = u32::try_from(rng.below(0x1_0000)).expect("a code");
                if !(0xD800..=0xDFFF).contains(&code) {
                    break code;
                }
            };
            if rng.one_in(2) {
                out.push_str(&format!("\\u{code:04x}"));
            } else {
                out.push_str(&format!("\\u{code:04X}"));
            }
        }
        700..=799 => {
            let ranges: [(u32, u32); 4] = [
                (0x80, 0x800),
                (0x800, 0xD800),
                (0xE000, 0x1_0000),
                (0x1_0000, 0x11_0000),
            ];
            let (low, high) = *rng.pick(&ranges);
            let code = low + u32::try_from(rng.below(u64::from(high - low))).expect("a code");
            out.extend(char::from_u32(code));
        }
        800..=849 => {
            let offset = u32::try_from(rng.below(0x10_0000)).expect("a code");
            out.push_str(&format!(
                "\\u{:04x}\\u{:04X}",
                0xD800 + (offset >> 10),
                0xDC00 + (offset & 0x3FF)
            ));
        }
        850..=899 => out.push_str(rng.word(&[
            "\u{7f}",
            "\u{80}",
            "\u{9f}",
            "\u{feff}",
            "\u{fffd}",
            "\u{ffff}",
            "\u{10ffff}",
        ])),
        900..=949 => out.push_str(rng.word(&[
            "\\u0000", "\\u001f", "\\u007f", "\\u2028", "\\uFFFF", "\\u000b",
        ])),
        950..=969 => out.push_str(rng.word(&[
            "\\ud800",
            "\\udc00",
            "\\udbff\\u0041",
            "\\ud800\\ud800",
            "\\ud800\\u12",
        ])),
        970..=984 => out.push(char::from(
            u8::try_from(rng.below(0x20)).expect("a control"),
        )),
        _ => out.push_str(rng.word(&["\\x", "\\u12", "\\U0041", "\\", "\\'"])),
    }
}

fn number(rng: &mut Rng, out: &mut String) {
    let roll = rng.below(1000);
    if roll < 10 {
        out.push_str(rng.word(&["NaN", "Infinity", "-Infinity", "-NaN", "Nan", "infinity"]));
        return;
    }
    if roll < 20 {
        out.push_str(rng.word(&[
            "-0", "-0.0", "-00", "-0.000", "01", "-01", "00", ".5", "1.", "-", "+1", "1e", "1.e5",
        ]));
        return;
    }
    if rng.one_in(4) {
        out.push('-');
    }
    let decimal = rng.one_in(2);
    let longest = if rng.one_in(8) { 18 } else { 9 };
    let whole_digits = if decimal && rng.one_in(3) {
        0
    } else {
        1 + rng.below_usize(longest)
    };
    if whole_digits == 0 {
        out.push('0');
    } else {
        out.push(char::from(
            b'1' + u8::try_from(rng.below(9)).expect("a digit"),
        ));
        rng.digits(whole_digits - 1, out);
    }
    if decimal {
        out.push('.');
        let zeros = if rng.one_in(3) { 7 } else { 2 };
        out.push_str(&"0".repeat(rng.below_usize(zeros)));
        let longest = if rng.one_in(6) { 17 } else { 8 };
        let more = 1 + rng.below_usize(longest);
        rng.digits(more, out);
        out.push_str(&"0".repeat(rng.below_usize(3)));
    }
    if rng.one_in(40) {
        out.push(*rng.pick(&['e', 'E']));
        out.push_str(rng.word(&["", "+", "-"]));
        let count = 1 + rng.below_usize(3);
        rng.digits(count, out);
    }
}

fn literal(rng: &mut Rng, out: &mut String) {
    let words: &[&str] = if rng.one_in(60) {
        &["tru", "nul", "True", "fals", "nulll", "truex"]
    } else {
        &["true", "false", "null"]
    };
    out.push_str(rng.word(words));
}

fn mutate(rng: &mut Rng, bytes: &mut Vec<u8>) {
    if bytes.is_empty() {
        return;
    }
    let at = rng.below_usize(bytes.len());
    let byte = u8::try_from(rng.below(256)).expect("a byte");
    match rng.below(4) {
        0 => {
            bytes.remove(at);
        }
        1 => bytes.insert(at, byte),
        2 => bytes[at] = byte,
        _ => bytes.truncate(at),
    }
}
