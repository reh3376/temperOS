//! A reader broken in one way is caught. Each break below must change at least one answer: of
//! Forge's vectors, or of the sets compared with Forge's reader. A break the tests did not catch
//! would be a rule nothing holds.

use super::compare;
use super::forge::{self, Answer};
use super::vectors::{self, Row};
use crate::{Break, Rules, sha256_hex};

/// The rules with one rule broken.
fn broken(rule: Break) -> Rules {
    Rules {
        broken: Some(rule),
        ..Rules::FORM
    }
}

/// Where a reader under these rules gives another answer: "Forge's vectors", or the names of
/// the compared sets. Shown with `cargo test faults -- --nocapture`.
fn caught_by(rules: &Rules, rows: &[Row]) -> Vec<&'static str> {
    let mut by = Vec::new();
    if rows
        .iter()
        .any(|row| row.differs(&forge::answer(&row.input, rules)).is_some())
    {
        by.push("Forge's vectors");
    }
    for set in compare::sets() {
        if !compare::differences(set, rules).is_empty() {
            by.push(set.name);
        }
    }
    by
}

fn caught(rules: &Rules, rows: &[Row]) -> bool {
    let by = caught_by(rules, rows);
    println!("{rules:?}: caught by {by:?}");
    !by.is_empty()
}

#[test]
fn a_reader_with_one_rule_broken_is_caught() {
    let rows: Vec<Row> = vectors::boundary()
        .into_iter()
        .chain(vectors::generated())
        .collect();
    // Otherwise every break below would be "caught".
    assert!(
        caught_by(&Rules::FORM, &rows).is_empty(),
        "the reader as it is differs"
    );
    let breaks = [
        Break::ByteOrderMarkRead,
        Break::Utf8Unchecked,
        Break::FormFeedIsWhiteSpace,
        Break::TopLevelUnchecked,
        Break::LoneSurrogateRead,
        Break::KeyNotAsciiRead,
        Break::KeyNotAsciiEarly,
        Break::DuplicateKeyRead,
        Break::NonNumberRead,
        Break::ExponentRead,
        Break::NegativeZeroRead,
        Break::RangeTooWide,
        Break::KeysInReadOrder,
        Break::IntegrityHashed,
    ];
    let missed: Vec<Break> = breaks
        .into_iter()
        .filter(|&rule| !caught(&broken(rule), &rows))
        .collect();
    assert!(missed.is_empty(), "nothing caught: {missed:?}");
}

#[test]
fn a_reader_with_a_limit_moved_is_caught() {
    let rows: Vec<Row> = vectors::boundary()
        .into_iter()
        .chain(vectors::generated())
        .collect();
    let form = Rules::FORM;
    let moved = [
        (
            "the size limit one too low",
            Rules {
                max_bytes: form.max_bytes - 1,
                ..form
            },
        ),
        (
            "the size limit one too high",
            Rules {
                max_bytes: form.max_bytes + 1,
                ..form
            },
        ),
        (
            "the nesting limit one too low",
            Rules {
                max_depth: form.max_depth - 1,
                ..form
            },
        ),
        (
            "the nesting limit one too high",
            Rules {
                max_depth: form.max_depth + 1,
                ..form
            },
        ),
        (
            "the integer limit one too low",
            Rules {
                max_integer_digits: form.max_integer_digits - 1,
                ..form
            },
        ),
        (
            "the integer limit one too high",
            Rules {
                max_integer_digits: form.max_integer_digits + 1,
                ..form
            },
        ),
        (
            "the significant-digit limit one too low",
            Rules {
                max_significant_digits: form.max_significant_digits - 1,
                ..form
            },
        ),
        (
            "the significant-digit limit one too high",
            Rules {
                max_significant_digits: form.max_significant_digits + 1,
                ..form
            },
        ),
    ];
    let missed: Vec<&str> = moved
        .iter()
        .filter(|(_, rules)| !caught(rules, &rows))
        .map(|(name, _)| *name)
        .collect();
    assert!(missed.is_empty(), "nothing caught: {missed:?}");
}

/// A change to canonical bytes.
type Change = fn(&str) -> String;

/// A writer broken in one way, modelled as a change to the canonical bytes it gives, as Forge's
/// Go tests model it.
#[test]
fn a_writer_broken_in_one_way_is_caught() {
    let rows = vectors::boundary();
    let changes: [(&str, Change); 6] = [
        ("U+007F left as it is", |s| s.replace("\\u007f", "\u{7f}")),
        ("hex digits in upper case", |s| upper_hex(s)),
        ("the solidus escaped", |s| s.replace('/', "\\/")),
        ("white space after a comma", |s| s.replace(',', ", ")),
        ("a whole decimal written without its point", |s| {
            drop_point_zero(s)
        }),
        ("trailing zeros of a decimal kept", |s| {
            s.replace(".5", ".50")
        }),
    ];
    for (name, change) in changes {
        let caught = rows.iter().any(|row| {
            let mut got = forge::answer(&row.input, &Rules::FORM);
            if let Answer::Read {
                canonical,
                digest,
                spec_hash,
            } = &mut got
            {
                let text = String::from_utf8(canonical.clone()).expect("canonical bytes are ASCII");
                let changed = change(&text);
                if changed != text {
                    *digest = sha256_hex(changed.as_bytes());
                    *spec_hash = digest.clone();
                    *canonical = changed.into_bytes();
                }
            }
            row.differs(&got).is_some()
        });
        assert!(caught, "no vector caught: {name}");
    }
}

fn upper_hex(text: &str) -> String {
    let mut out = String::new();
    let mut rest = text;
    while let Some(at) = rest.find("\\u") {
        let (before, after) = rest.split_at(at);
        out.push_str(before);
        let end = (2 + 4).min(after.len());
        out.push_str(&after[..end].to_uppercase().replacen("\\U", "\\u", 1));
        rest = &after[end..];
    }
    out.push_str(rest);
    out
}

/// `1.0` written `1`, as RFC 8785 writes it.
fn drop_point_zero(text: &str) -> String {
    let bytes = text.as_bytes();
    let mut out = String::new();
    let mut index = 0;
    while index < bytes.len() {
        let ends = bytes
            .get(index + 2)
            .is_none_or(|b| matches!(b, b',' | b'}' | b']'));
        if bytes[index] == b'.'
            && bytes.get(index + 1) == Some(&b'0')
            && ends
            && index > 0
            && bytes[index - 1].is_ascii_digit()
        {
            index += 2;
            continue;
        }
        out.push(char::from(bytes[index]));
        index += 1;
    }
    out
}
