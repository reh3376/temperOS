//! Forge at the pinned commit: the pin, the fetched files, and Forge's Python reader's answers.

use std::fmt::Write as _;
use std::fs;
use std::io::Write as _;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::OnceLock;

use serde_json::Value;

use crate::{Document, Refused, Rules, read_with};

/// The repository's top folder.
pub fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The pin, read as `contracts/fetch_forge.py` reads it.
pub struct Pin {
    pub commit: String,
    pub hashed_documents: usize,
}

pub fn pin() -> &'static Pin {
    static PIN: OnceLock<Pin> = OnceLock::new();
    PIN.get_or_init(|| {
        let path = root().join("contracts/forge.pin");
        let text = fs::read_to_string(&path).expect("contracts/forge.pin is readable");
        let mut commit = None;
        let mut hashed = None;
        for line in text.lines().map(str::trim) {
            if line.is_empty() || line.starts_with('#') {
                continue;
            }
            let (key, value) = line.split_once('=').expect("a pin line is 'key = value'");
            match key.trim() {
                "commit" => commit = Some(value.trim().to_owned()),
                "hashed_documents" => hashed = value.trim().parse().ok(),
                _ => {}
            }
        }
        Pin {
            commit: commit.expect("the pin names a commit"),
            hashed_documents: hashed.expect("the pin gives hashed_documents as a number"),
        }
    })
}

/// Forge's files at the pinned commit. There is no skip: without them the tests fail.
pub fn tree() -> PathBuf {
    let tree = root().join(".forge").join(&pin().commit);
    assert!(
        tree.join(".git").is_dir(),
        "Forge is not fetched at the pinned commit {}: run `python3 -I contracts/fetch_forge.py` first",
        pin().commit
    );
    tree
}

pub fn testdata() -> PathBuf {
    tree().join("forge-core/src/go/c14n/testdata")
}

/// A JSON file, read with serde_json: the reader under test never reads its own test data.
pub fn load(path: &Path) -> Value {
    let data = fs::read(path).unwrap_or_else(|e| panic!("{} cannot be read: {e}", path.display()));
    serde_json::from_slice(&data)
        .unwrap_or_else(|e| panic!("{} cannot be decoded: {e}", path.display()))
}

/// Every JSON file in Forge's tree, by path, sorted.
pub fn json_files() -> Vec<PathBuf> {
    let mut found = Vec::new();
    let mut pending = vec![tree()];
    while let Some(folder) = pending.pop() {
        for entry in fs::read_dir(&folder).expect("the fetched tree is readable") {
            let path = entry.expect("a folder entry").path();
            if path.file_name().is_some_and(|name| name == ".git") {
                continue;
            }
            if path.is_dir() {
                pending.push(path);
            } else if path.extension().is_some_and(|ext| ext == "json") {
                found.push(path);
            }
        }
    }
    found.sort();
    found
}

pub fn base64(text: &str) -> Vec<u8> {
    fn value(c: u8) -> u32 {
        match c {
            b'A'..=b'Z' => u32::from(c - b'A'),
            b'a'..=b'z' => u32::from(c - b'a') + 26,
            b'0'..=b'9' => u32::from(c - b'0') + 52,
            b'+' => 62,
            b'/' => 63,
            _ => panic!("{c:#x} is not base64"),
        }
    }
    let bytes: Vec<u8> = text.bytes().filter(|&c| c != b'=').collect();
    let mut out = Vec::with_capacity(bytes.len() * 3 / 4);
    for chunk in bytes.chunks(4) {
        let mut word = 0u32;
        for (i, &c) in chunk.iter().enumerate() {
            word |= value(c) << (18 - 6 * i);
        }
        let take = chunk.len() - 1;
        out.extend_from_slice(&word.to_be_bytes()[1..=take]);
    }
    out
}

pub fn hex(data: &[u8]) -> String {
    let mut out = String::with_capacity(data.len() * 2);
    for byte in data {
        let _ = write!(out, "{byte:02x}");
    }
    out
}

fn unhex(text: &str) -> Vec<u8> {
    (0..text.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&text[i..i + 2], 16).expect("hex"))
        .collect()
}

/// An answer: the canonical bytes, digest and spec hash, or the cause's code.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Answer {
    Read {
        canonical: Vec<u8>,
        digest: String,
        spec_hash: String,
    },
    Refused(String),
}

impl Answer {
    pub fn of(result: Result<Document, Refused>) -> Answer {
        match result {
            Ok(document) => Answer::Read {
                canonical: document.canonical,
                digest: document.digest,
                spec_hash: document.spec_hash,
            },
            Err(refused) => Answer::Refused(refused.cause.code().to_owned()),
        }
    }

    pub fn cause(&self) -> Option<&str> {
        match self {
            Answer::Refused(cause) => Some(cause),
            Answer::Read { .. } => None,
        }
    }
}

/// This reader's answer, under the given rules.
pub fn answer(data: &[u8], rules: &Rules) -> Answer {
    Answer::of(read_with(data, rules))
}

/// Forge's Python reader's answer for each document, from one run of tests/forge_answers.py.
pub fn forge_answers(documents: &[Vec<u8>]) -> Vec<Answer> {
    let driver = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/forge_answers.py");
    let mut child = Command::new("python3")
        .args(["-I", "-B"])
        .arg(&driver)
        .arg(tree().join("forge-core/src/python"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("python3 runs Forge's reader");
    let mut input = String::new();
    for document in documents {
        input.push_str(&hex(document));
        input.push('\n');
    }
    let mut stdin = child.stdin.take().expect("the driver's input");
    let writer = std::thread::spawn(move || stdin.write_all(input.as_bytes()));
    let output = child.wait_with_output().expect("Forge's reader finishes");
    writer
        .join()
        .expect("the writer thread")
        .expect("the documents reach Forge's reader");
    assert!(
        output.status.success(),
        "Forge's reader failed: {}",
        String::from_utf8_lossy(&output.stderr)
    );
    let text = String::from_utf8(output.stdout).expect("the driver writes ASCII");
    let answers: Vec<Answer> = text
        .lines()
        .map(|line| {
            let mut words = line.split(' ');
            match (words.next(), words.next(), words.next(), words.next()) {
                (Some("read"), Some(canonical), Some(digest), Some(spec_hash)) => Answer::Read {
                    canonical: unhex(canonical),
                    digest: digest.to_owned(),
                    spec_hash: spec_hash.to_owned(),
                },
                (Some("refused"), Some(cause), None, None) => Answer::Refused(cause.to_owned()),
                _ => panic!("Forge's reader answered {line:?}"),
            }
        })
        .collect();
    assert_eq!(answers.len(), documents.len(), "one answer per document");
    answers
}
