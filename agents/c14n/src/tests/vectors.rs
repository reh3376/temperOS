//! The reader held to Forge's vectors, to the spec hashes stored in Forge, to the governed list
//! of causes, and its digest to the published SHA-256 examples.

use std::fs;

use serde_json::{Value, json};

use super::forge::{self, Answer};
use crate::{
    Cause, DECIMALS_BELOW, MAX_BYTES, MAX_DEPTH, MAX_INTEGER_DIGITS, MAX_SIGNIFICANT_DIGITS, Rules,
    SMALLEST_DECIMAL, read, sha256_hex,
};

/// One row of vectors.json or generated.json.
pub struct Row {
    pub rule: String,
    pub name: String,
    pub file: Option<String>,
    pub input: Vec<u8>,
    pub canonical: Option<Vec<u8>>,
    pub digest: Option<String>,
    pub spec_hash: Option<String>,
    pub cause: Option<String>,
}

impl Row {
    fn of(value: &Value) -> Row {
        let text = |key: &str| value.get(key).and_then(Value::as_str).map(str::to_owned);
        let input = match value.get("input_parts").and_then(Value::as_array) {
            None => forge::base64(&text("input").expect("a row has an input")),
            Some(parts) => {
                // [head in base64, a byte, how many times, tail in base64]
                let head = forge::base64(parts[0].as_str().expect("the head"));
                let byte = u8::try_from(parts[1].as_u64().expect("the byte")).expect("a byte");
                let count =
                    usize::try_from(parts[2].as_u64().expect("the count")).expect("a count");
                let tail = forge::base64(parts[3].as_str().expect("the tail"));
                [head, vec![byte; count], tail].concat()
            }
        };
        Row {
            rule: text("rule").unwrap_or_default(),
            name: text("name").unwrap_or_default(),
            file: text("file"),
            input,
            canonical: text("canonical").map(String::into_bytes),
            digest: text("digest"),
            spec_hash: text("spec_hash"),
            cause: text("cause"),
        }
    }

    /// How the answer differs from the row, or None when it does not.
    pub fn differs(&self, got: &Answer) -> Option<String> {
        match (&self.cause, got) {
            (Some(want), Answer::Refused(cause)) if want == cause => None,
            (Some(want), _) => Some(format!("{got:?}; want the cause {want}")),
            (None, Answer::Refused(cause)) => Some(format!("refused with {cause}; want it read")),
            (
                None,
                Answer::Read {
                    canonical,
                    digest,
                    spec_hash,
                },
            ) => {
                if self
                    .canonical
                    .as_ref()
                    .is_some_and(|want| want != canonical)
                {
                    return Some(format!(
                        "canonical {:?}",
                        String::from_utf8_lossy(canonical)
                    ));
                }
                if self.digest.as_ref() != Some(digest)
                    || self.spec_hash.as_ref() != Some(spec_hash)
                {
                    return Some(format!("digest {digest}, spec hash {spec_hash}"));
                }
                None
            }
        }
    }
}

pub fn boundary() -> Vec<Row> {
    let file = forge::load(&forge::testdata().join("vectors.json"));
    file["vectors"]
        .as_array()
        .expect("vectors")
        .iter()
        .map(Row::of)
        .collect()
}

pub fn generated() -> Vec<Row> {
    let file = forge::load(&forge::testdata().join("generated.json"));
    file["documents"]
        .as_array()
        .expect("documents")
        .iter()
        .map(Row::of)
        .collect()
}

#[test]
fn the_limits_are_the_vectors() {
    let want = json!({
        "bytes": MAX_BYTES,
        "depth": MAX_DEPTH,
        "integer_digits": MAX_INTEGER_DIGITS,
        "significant_digits": MAX_SIGNIFICANT_DIGITS,
        "smallest_decimal": SMALLEST_DECIMAL,
        "decimals_below": DECIMALS_BELOW,
    });
    for name in ["vectors.json", "chars.json", "generated.json"] {
        let file = forge::load(&forge::testdata().join(name));
        assert_eq!(
            file["limits"], want,
            "{name} holds other limits than this reader"
        );
    }
}

#[test]
fn every_boundary_vector() {
    let rows = boundary();
    assert!(rows.len() >= 150, "only {} boundary vectors", rows.len());
    let mut problems = Vec::new();
    for row in &rows {
        if let Some(file) = &row.file {
            let held = fs::read(forge::testdata().join(file)).expect("the vector's file");
            if held != row.input {
                problems.push(format!("{}: {file} is not the row's input", row.name));
            }
        }
        if let Some(problem) = row.differs(&forge::answer(&row.input, &Rules::FORM)) {
            problems.push(format!("{} ({}): {problem}", row.name, row.rule));
        }
    }
    assert!(
        problems.is_empty(),
        "{} of {} vectors differ:\n{}",
        problems.len(),
        rows.len(),
        problems.join("\n")
    );
}

#[test]
fn every_generated_vector() {
    let rows = generated();
    let mut problems = Vec::new();
    for (index, row) in rows.iter().enumerate() {
        if let Some(problem) = row.differs(&forge::answer(&row.input, &Rules::FORM)) {
            problems.push(format!("document {index}: {problem}"));
        }
    }
    assert!(
        problems.is_empty(),
        "{} generated documents differ:\n{}",
        problems.len(),
        problems.join("\n")
    );
    let refused = rows.iter().filter(|row| row.cause.is_some()).count();
    assert_eq!(
        (rows.len() - refused, refused),
        (500, 500),
        "accepted and refused"
    );
}

/// A block of chars.json, made from the rule the file states, as another repository makes it.
pub fn block(index: u32, size: u32) -> (Vec<u8>, Vec<u8>) {
    let mut raw = String::from("{\"s\":\"");
    let mut escaped = raw.clone();
    for code in index * size..(index + 1) * size {
        let Some(character) = char::from_u32(code) else {
            continue; // a surrogate
        };
        match character {
            '\u{0}'..='\u{1f}' => raw.push_str(&format!("\\u{code:04X}")),
            '"' => raw.push_str("\\\""),
            '\\' => raw.push_str("\\\\"),
            _ => raw.push(character),
        }
        if code <= 0xFFFF {
            escaped.push_str(&format!("\\u{code:04X}"));
        } else {
            let offset = code - 0x10000;
            escaped.push_str(&format!(
                "\\u{:04X}\\u{:04X}",
                0xD800 + (offset >> 10),
                0xDC00 + (offset & 0x3FF)
            ));
        }
    }
    raw.push_str("\"}");
    escaped.push_str("\"}");
    (raw.into_bytes(), escaped.into_bytes())
}

#[test]
fn every_character_in_both_spellings() {
    let file = forge::load(&forge::testdata().join("chars.json"));
    let size = u32::try_from(file["block_size"].as_u64().expect("block_size")).expect("a size");
    let blocks = file["blocks"].as_array().expect("blocks");
    assert_eq!((size, blocks.len()), (4096, 272), "block size and blocks");
    let mut problems = Vec::new();
    for row in blocks {
        let index = u32::try_from(row[0].as_u64().expect("index")).expect("an index");
        let (raw, escaped) = block(index, size);
        if sha256_hex(&raw) != row[1] || sha256_hex(&escaped) != row[2] {
            problems.push(format!(
                "block {index}: the inputs made here differ from the generator's"
            ));
            continue;
        }
        for (spelling, data) in [("raw", &raw), ("escaped", &escaped)] {
            match read(data) {
                Err(refused) => problems.push(format!("block {index}, {spelling}: {refused}")),
                Ok(document) if document.digest() != row[3] => {
                    problems.push(format!(
                        "block {index} (U+{:04X}), {spelling}: canonical bytes differ",
                        index * size
                    ));
                }
                Ok(_) => {}
            }
        }
    }
    assert!(problems.is_empty(), "{}", problems.join("\n"));
}

#[test]
fn canonical_bytes_read_again_give_themselves() {
    let mut checked = 0;
    for row in boundary().into_iter().chain(generated()) {
        let Ok(document) = read(&row.input) else {
            continue;
        };
        if document.canonical().len() > MAX_BYTES {
            continue;
        }
        let again = read(document.canonical()).expect("canonical bytes are read");
        assert_eq!(
            again.canonical(),
            document.canonical(),
            "{}: read again",
            row.name
        );
        checked += 1;
    }
    assert!(checked >= 500, "only {checked} documents checked");
}

/// The exit line of Phase 0, Part A, step 3: the same spec hash as Forge's own tooling, byte
/// for byte, for every document in Forge that records one.
#[test]
fn every_spec_hash_stored_in_forge() {
    let mut problems = Vec::new();
    let mut count = 0;
    for path in forge::json_files() {
        let data = fs::read(&path).expect("a Forge file");
        let Ok(value) = serde_json::from_slice::<Value>(&data) else {
            continue;
        };
        let Some(stored) = value.get("integrity").and_then(|i| i.get("spec_hash")) else {
            continue;
        };
        if !value["integrity"].is_object() {
            continue;
        }
        count += 1;
        let name = path
            .strip_prefix(forge::tree())
            .unwrap_or(&path)
            .display()
            .to_string();
        match read(&data) {
            Ok(document) if Some(document.spec_hash()) == stored.as_str() => {}
            Ok(document) => problems.push(format!(
                "{name}: spec hash {}, stored {stored}",
                document.spec_hash()
            )),
            Err(refused) => problems.push(format!("{name}: refused, {refused}")),
        }
    }
    assert_eq!(
        count,
        forge::pin().hashed_documents,
        "documents with a stored spec hash; the pin says"
    );
    assert!(
        problems.is_empty(),
        "{} of {count} differ:\n{}",
        problems.len(),
        problems.join("\n")
    );
}

#[test]
fn the_causes_are_the_governed_list() {
    let list =
        forge::load(&forge::tree().join("forge-core/contract/lists/c14n-refusals.list.json"));
    assert_eq!(list["list"], "c14n-refusals");
    let ids: Vec<&str> = list["entries"]
        .as_array()
        .expect("entries")
        .iter()
        .map(|entry| entry["id"].as_str().expect("an id"))
        .collect();
    let reading: Vec<&str> = Cause::ALL.iter().map(|cause| cause.code()).collect();
    assert_eq!(
        ids[..15],
        reading[..],
        "the reading causes, in the list's order"
    );
    assert_eq!(
        ids[15..],
        [
            "integrity-not-object",
            "hash-method-missing",
            "hash-method-unknown",
            "spec-hash-malformed"
        ],
        "the list's other causes are a verifier's"
    );
}

/// FIPS 180-4's examples, and the NIST test of a million letters.
#[test]
fn the_digest_is_sha256() {
    assert_eq!(
        sha256_hex(b""),
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    );
    assert_eq!(
        sha256_hex(b"abc"),
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    );
    assert_eq!(
        sha256_hex(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
        "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
    );
    assert_eq!(
        sha256_hex(&vec![b'a'; 1_000_000]),
        "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0"
    );
}

/// The library takes bytes and gives bytes and a digest. Which hash method a document names is
/// a verifier's question, under its own contract.
#[test]
fn the_library_knows_no_method_name() {
    let source = fs::read_to_string(forge::root().join("agents/c14n/src/lib.rs")).expect("lib.rs");
    assert!(
        !source.contains("hash_method"),
        "lib.rs reads a hash method"
    );
}
