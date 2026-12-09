//! The same answer as Forge's Python reader at the pinned commit, for documents the vectors do
//! not hold. The law: for every input, the same canonical bytes, digest and spec hash, or the
//! same cause. Offsets are not compared: the definition says they are not part of the form.
//!
//! Every document of every set goes to Forge's reader in one run, kept for the whole test run,
//! so the break tests (`faults`) compare against the same answers.

use std::collections::BTreeMap;
use std::fs;
use std::path::PathBuf;
use std::sync::OnceLock;

use super::forge::{self, Answer};
use super::generate;
use crate::{Cause, Rules};

/// The seed and size of the generated set. A run with another seed is
/// `C14N_SEED=<n> cargo test generated -- --ignored`.
pub const SEED: u64 = 11;
pub const GENERATED: usize = 20_000;

pub struct Set {
    pub name: &'static str,
    pub documents: Vec<Vec<u8>>,
    pub forge: Vec<Answer>,
}

/// Every set, with Forge's answers.
pub fn sets() -> &'static [Set] {
    static SETS: OnceLock<Vec<Set>> = OnceLock::new();
    SETS.get_or_init(|| {
        let named: Vec<(&'static str, Vec<Vec<u8>>)> = vec![
            ("every JSON file in Forge", forge_files()),
            ("every pair of one-character ASCII keys", key_pairs()),
            ("every pair of faults", fault_pairs()),
            ("inputs written by hand", by_hand()),
            ("documents kept after a disagreement", kept()),
            ("generated documents", generate::documents(SEED, GENERATED)),
        ];
        let all: Vec<Vec<u8>> = named
            .iter()
            .flat_map(|(_, docs)| docs.iter().cloned())
            .collect();
        let mut answers = forge::forge_answers(&all).into_iter();
        named
            .into_iter()
            .map(|(name, documents)| {
                let forge = answers.by_ref().take(documents.len()).collect();
                Set {
                    name,
                    documents,
                    forge,
                }
            })
            .collect()
    })
}

fn set(name: &str) -> &'static Set {
    sets()
        .iter()
        .find(|set| set.name == name)
        .expect("a set of that name")
}

/// The documents of a set on which this reader, under the given rules, differs from Forge.
pub fn differences(set: &Set, rules: &Rules) -> Vec<usize> {
    (0..set.documents.len())
        .filter(|&index| forge::answer(&set.documents[index], rules) != set.forge[index])
        .collect()
}

/// Fails with the first differences, each saved as a file to keep in tests/kept/ if it matters.
fn agrees(name: &str) {
    let set = set(name);
    let differ = differences(set, &Rules::FORM);
    if differ.is_empty() {
        return;
    }
    let folder = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../target/c14n-differences");
    fs::create_dir_all(&folder).expect("a folder for the differences");
    let mut lines = Vec::new();
    for &index in differ.iter().take(10) {
        let document = &set.documents[index];
        let file = folder.join(format!("{}-{index}.in", name.replace(' ', "-")));
        fs::write(&file, document).expect("the document is saved");
        lines.push(format!(
            "document {index} ({}): Forge {:?}, here {:?}",
            file.display(),
            set.forge[index],
            forge::answer(document, &Rules::FORM)
        ));
    }
    panic!(
        "{} of {} documents in \"{name}\" differ from Forge:\n{}",
        differ.len(),
        set.documents.len(),
        lines.join("\n")
    );
}

#[test]
fn agrees_with_forge_on_every_json_file_in_forge() {
    agrees("every JSON file in Forge");
}

#[test]
fn agrees_with_forge_on_every_pair_of_ascii_keys() {
    agrees("every pair of one-character ASCII keys");
}

#[test]
fn agrees_with_forge_on_every_pair_of_faults() {
    agrees("every pair of faults");
}

#[test]
fn agrees_with_forge_on_inputs_written_by_hand() {
    agrees("inputs written by hand");
}

#[test]
fn agrees_with_forge_on_kept_documents() {
    agrees("documents kept after a disagreement");
}

#[test]
fn agrees_with_forge_on_generated_documents() {
    agrees("generated documents");
}

/// The sets reach every cause, and the generated set is about half refused.
#[test]
fn the_sets_reach_every_cause() {
    let mut seen: BTreeMap<String, usize> = BTreeMap::new();
    for set in sets() {
        let mut here: BTreeMap<&str, usize> = BTreeMap::new();
        for answer in &set.forge {
            *here.entry(answer.cause().unwrap_or("read")).or_default() += 1;
            *seen
                .entry(answer.cause().unwrap_or("read").to_owned())
                .or_default() += 1;
        }
        // Shown with `cargo test -- --nocapture`.
        println!("{} ({} documents): {here:?}", set.name, set.documents.len());
    }
    for cause in Cause::ALL {
        assert!(
            seen.contains_key(cause.code()),
            "no document is refused with {cause}: {seen:?}"
        );
    }
    let generated = set("generated documents");
    let refused = generated
        .forge
        .iter()
        .filter(|answer| answer.cause().is_some())
        .count();
    let share = refused * 100 / generated.forge.len();
    assert!(
        (25..=75).contains(&share),
        "{share}% of the generated documents are refused"
    );
}

/// The same law with a seed of the caller's choice: `C14N_SEED=<n> cargo test generated -- --ignored`.
#[test]
#[ignore = "run by hand, with a seed of your choice"]
fn agrees_with_forge_on_generated_documents_from_another_seed() {
    let seed = std::env::var("C14N_SEED")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(SEED + 1);
    let documents = generate::documents(seed, GENERATED);
    let set = Set {
        name: "another seed",
        forge: forge::forge_answers(&documents),
        documents,
    };
    let differ = differences(&set, &Rules::FORM);
    assert!(
        differ.is_empty(),
        "seed {seed}: documents {:?} differ from Forge",
        &differ[..differ.len().min(10)]
    );
}

fn forge_files() -> Vec<Vec<u8>> {
    forge::json_files()
        .iter()
        .map(|path| fs::read(path).expect("a Forge file"))
        .collect()
}

/// Every ordered pair of distinct one-character ASCII keys: 128 × 127 documents.
fn key_pairs() -> Vec<Vec<u8>> {
    let spell = |code: u8| match code {
        b'"' => "\\\"".to_owned(),
        b'\\' => "\\\\".to_owned(),
        0..=0x1F => format!("\\u{code:04x}"),
        _ => char::from(code).to_string(),
    };
    let mut documents = Vec::new();
    for first in 0..=0x7Fu8 {
        for second in (0..=0x7Fu8).filter(|&code| code != first) {
            documents
                .push(format!("{{\"{}\":1,\"{}\":2}}", spell(first), spell(second)).into_bytes());
        }
    }
    documents
}

/// One member for each cause a document's content can give, with a key of its own.
fn faults(tag: &str) -> Vec<String> {
    vec![
        format!("\"n{tag}\":\"\\q\""),
        format!("\"s{tag}\":\"\\ud800\""),
        format!("\"\u{e9}{tag}\":1"),
        format!("\"d{tag}\":1,\"d{tag}\":2"),
        format!("\"f{tag}\":NaN"),
        format!("\"e{tag}\":1e5"),
        format!("\"z{tag}\":-0"),
        format!("\"i{tag}\":1234567890123456"),
        format!("\"m{tag}\":0.1234567890123456"),
        format!("\"r{tag}\":0.00001"),
        format!("\"t{tag}\":{}{}", "[".repeat(32), "]".repeat(32)),
        format!("\"w{tag}\":1\u{c}"),
    ]
}

/// Every ordered pair of faults, side by side and one level down; each fault alone inside every
/// fault of the whole document (a byte-order mark, a byte that is not UTF-8, a top level that is
/// not an object, a document past the size limit).
fn fault_pairs() -> Vec<Vec<u8>> {
    let mut documents = Vec::new();
    for first in faults("1") {
        for second in faults("2") {
            documents.push(format!("{{{first},{second}}}").into_bytes());
            documents.push(format!("{{\"o\":{{{first}}},\"p\":{{{second}}}}}").into_bytes());
        }
    }
    for fault in faults("1") {
        documents.push([&b"\xEF\xBB\xBF{"[..], fault.as_bytes(), b"}"].concat());
        documents.push([&b"{"[..], fault.as_bytes(), b",\"u\":\"\xFF\"}"].concat());
        documents.push([&b"{\"u\":\"\xFF\","[..], fault.as_bytes(), b"}"].concat());
        documents.push(format!("[{{{fault}}}]").into_bytes());
        let pad = "x".repeat(crate::MAX_BYTES);
        documents.push(format!("{{{fault},\"pad\":\"{pad}\"}}").into_bytes());
    }
    documents
}

/// Inputs written by hand: those of the review of Forge's pull request 241, and the edges of
/// numbers and strings. Among them, the behaviours Forge's vectors do not pin, at the pinned
/// commit: a form feed before the brace; a key that is not ASCII and breaks the grammar; a
/// top-level member `integrity` written with an escape; and a member `integrity` below the top
/// level of a document that has one at the top, which the spec hash keeps.
fn by_hand() -> Vec<Vec<u8>> {
    let e = "\u{e9}";
    let mut inputs: Vec<Vec<u8>> = [
        "\u{c}{}",
        "",
        "   ",
        &format!("{{\"{e}\\x\":1}}"),
        &format!("{{\"{e}\u{1}\":1}}"),
        &format!("{{\"{e}\\u0001\":1}}"),
        &format!("{{\"{e}"),
        &format!("{{\"a\":1,\"{e}\":NaN}}"),
        r#"{"a":-01}"#,
        r#"{"a":-00}"#,
        r#"{"a":-NaN}"#,
        r#"{"a":Nan}"#,
        r#"{"a":NaN"#,
        r#"{"a":1e5"#,
        r#"{"a":"\ud800\u12"}"#,
        r#"{"a":"\ud800"#,
        r#"{"a":"\ud800\ud800"}"#,
        r#"{"a":"\udc00"}"#,
        r#"{"\u0069ntegrity":{"x":1},"a":1}"#,
        r#"{"integrity":{"x":1},"a":1}"#,
        r#"{"x":{"integrity":1}}"#,
        r#"{"integrity":1}"#,
        r#"{"integrity":{}}"#,
        r#"{"integrity":{"integrity":1},"x":{"integrity":2}}"#,
        r#"{"integrity":1,"x":[{"integrity":2}]}"#,
        r#"{"\u0069ntegrity":1,"x":{"integrit\u0079":2}}"#,
        r#"{"a":1}"#,
        r#"{"a":9999999999999999.5}"#,
        r#"{"a":10000000000000000.0}"#,
        r#"{"a":1000000000000000.0}"#,
        r#"{"a":0.1234567890123450}"#,
        r#"{"a":0.00010}"#,
        r#"{"a":-0.0000}"#,
        r#"{"a":-0.0e1}"#,
        "{\"a\":\"\u{7f}\"}",
        r#"{"\u0000":1,"":2}"#,
        r#"{"a":"\u00E9\uD83D\uDE00"}"#,
        "{\"a\":1}\r\n",
        "{\"a\":1}\u{0}",
        r#"{"a":1,}"#,
        r#"{"a":[1,2,]}"#,
        r#"{"a" :1 , "b" : 2 }"#,
        r#"{"a":.5}"#,
        r#"{"a":1.}"#,
        r#"{"a":+1}"#,
        r#"{"a":01}"#,
        r#"{"a":Infinityx}"#,
        r#"{"a":-Infinity}"#,
        r#"{"a":-Inf}"#,
        r#"{"a":nullx}"#,
        "\u{feff}{}",
    ]
    .iter()
    .map(|text| text.as_bytes().to_vec())
    .collect();
    inputs.push(format!("{{\"a\":{}{}}}", "[".repeat(31), "]".repeat(31)).into_bytes());
    inputs.push(format!("{{\"a\":{}{}}}", "[".repeat(32), "]".repeat(32)).into_bytes());
    inputs.push(b"\xEF\xBB\xBF".to_vec());
    inputs.push(b"{\"a\":\"\xFF\"}".to_vec());
    inputs.push(b"{\"a\":\"\xED\xA0\x80\"}".to_vec());
    inputs
}

/// Documents kept in tests/kept/ after a disagreement with Forge, one file each.
fn kept() -> Vec<Vec<u8>> {
    let folder = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/kept");
    let mut files: Vec<PathBuf> = fs::read_dir(&folder)
        .expect("tests/kept/ exists")
        .map(|entry| entry.expect("an entry").path())
        .filter(|path| path.extension().is_some_and(|ext| ext == "in"))
        .collect();
    files.sort();
    files
        .iter()
        .map(|path| fs::read(path).expect("a kept document"))
        .collect()
}
