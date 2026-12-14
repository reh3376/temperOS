//! The threat model beside this crate (`THREAT-MODEL.md`) is held to the code.
//!
//! - Every test it names is one this test binary runs. The binary itself is asked for its tests
//!   and for those it ignores, so a test that is commented out, compiled out, ignored or left
//!   out of the module list is not there, however its source reads.
//! - Every line of CI it names is a whole line of the workflow, comments aside.
//! - Every threat is held by a test, a line of CI, an open gap or an accepted risk that the
//!   model defines, or says it is withdrawn.
//! - The Forge pin it was reviewed at is the pin.
//! - The CI job is as the model says: it can only read, it uses no secret, its one action is
//!   the checkout, named by a commit id, and no step's failure is let pass (T-14, T-15).
//! - The library's public functions are the seven the model was written for (T-05).
//!
//! The model is read as GitHub draws it: a code span is closed by as many backticks as opened
//! it, and a table row may leave out the bar at either end. A checker that found nothing to
//! check would pass for the wrong reason, so the model's size is checked too, and so is the
//! checker: a model, or a workflow, broken in one way is caught.
//!
//! What this does not show: that a named test can fail for the reason the model gives, or that
//! a named line of CI does what the model says of it. The workflow is read as text, not as
//! YAML. It catches a model and its code drifting apart, not a change made to deceive it. The
//! person who reviews a change is the check on those.

use std::collections::BTreeSet;
use std::fs;
use std::process::Command;
use std::sync::OnceLock;

use super::forge;

/// The tests this test binary holds, and those among them it ignores.
struct Held {
    all: BTreeSet<String>,
    ignored: BTreeSet<String>,
}

/// Asked of the binary itself, once.
fn held() -> &'static Held {
    static HELD: OnceLock<Held> = OnceLock::new();
    HELD.get_or_init(|| Held {
        all: listed(&[]),
        ignored: listed(&["--ignored"]),
    })
}

/// The tests this binary lists when run with `--list` and the arguments given.
fn listed(extra: &[&str]) -> BTreeSet<String> {
    let binary = std::env::current_exe().expect("the path of the test binary");
    let output = Command::new(binary)
        .args(["--list", "--format", "terse"])
        .args(extra)
        .output()
        .expect("the test binary lists its tests");
    assert!(output.status.success(), "the test binary lists its tests");
    String::from_utf8(output.stdout)
        .expect("the list is text")
        .lines()
        .filter_map(|line| line.strip_suffix(": test"))
        .map(str::to_owned)
        .collect()
}

/// The code spans of one line or one cell, as Markdown reads them: a run of backticks opens a
/// span, and the next run of the same length closes it.
fn code_spans(text: &str) -> Vec<&str> {
    let bytes = text.as_bytes();
    let run = |at: usize| bytes[at..].iter().take_while(|&&byte| byte == b'`').count();
    let mut spans = Vec::new();
    let mut at = 0;
    while at < bytes.len() {
        if bytes[at] != b'`' {
            at += 1;
            continue;
        }
        let open = run(at);
        let start = at + open;
        let mut seek = start;
        let mut close = None;
        while seek < bytes.len() && close.is_none() {
            if bytes[seek] == b'`' {
                let length = run(seek);
                if length == open {
                    close = Some(seek);
                }
                seek += length;
            } else {
                seek += 1;
            }
        }
        match close {
            Some(end) => {
                spans.push(text[start..end].trim());
                at = end + open;
            }
            None => at = start,
        }
    }
    spans
}

/// The cells of a table row as GitHub reads one: split at each bar, the bar at either end
/// optional. Nothing for a line with no bar.
fn cells(line: &str) -> Vec<&str> {
    let line = line.trim();
    if !line.contains('|') {
        return Vec::new();
    }
    let line = line.strip_prefix('|').unwrap_or(line);
    let line = line.strip_suffix('|').unwrap_or(line);
    line.split('|').map(str::trim).collect()
}

/// Whether the word is the letter, a hyphen and digits: `T-01`, `G-3`, `A-12`.
fn is_id(word: &str, letter: char) -> bool {
    let mut characters = word.chars();
    characters.next() == Some(letter)
        && characters.next() == Some('-')
        && word.len() > 2
        && characters.all(|c| c.is_ascii_digit())
}

/// Every id of the kind in the text, wherever it stands.
fn ids_in(text: &str, letter: char) -> Vec<&str> {
    text.split(|c: char| !(c.is_ascii_alphanumeric() || c == '-'))
        .filter(|word| is_id(word, letter))
        .collect()
}

/// The rows that define an id of the kind: those whose first cell is one.
fn defined<'a, 'r>(rows: &'r [Vec<&'a str>], letter: char) -> Vec<&'r Vec<&'a str>> {
    rows.iter()
        .filter(|row| row.first().is_some_and(|first| is_id(first, letter)))
        .collect()
}

/// Whether the cell begins with the word, in either case.
fn begins(cell: &str, word: &str) -> bool {
    cell.get(..word.len())
        .is_some_and(|start| start.eq_ignore_ascii_case(word))
}

/// The workflow's lines without their comments and without the dash of a list item.
/// One line of the workflow without its comment, its indentation and the dash of a list item.
fn bare(line: &str) -> Option<&str> {
    let line = line.split(" #").next().unwrap_or(line).trim();
    if line.is_empty() || line.starts_with('#') {
        return None;
    }
    Some(line.strip_prefix("- ").unwrap_or(line).trim())
}

fn workflow_lines(workflow: &str) -> Vec<&str> {
    workflow.lines().filter_map(bare).collect()
}

/// The job of the workflow that builds and tests the reader.
const JOB: &str = "agents";

/// The workflow's lines without those of any job but `job`. Two jobs can hold the same words,
/// so a line that the model names stands in the reader's own job or at the top of the workflow.
fn lines_of<'a>(workflow: &'a str, job: &str) -> Vec<&'a str> {
    let (mut in_jobs, mut another) = (false, false);
    let mut lines = Vec::new();
    for line in workflow.lines() {
        let Some(text) = bare(line) else { continue };
        let indent = line.len() - line.trim_start().len();
        if indent == 0 {
            in_jobs = text == "jobs:";
            another = false;
        } else if in_jobs && indent == 2 {
            another = text.strip_suffix(':') != Some(job);
        }
        if !another {
            lines.push(text);
        }
    }
    lines
}

/// Whether the text is a whole line of the workflow, or the whole of what a step runs or uses.
fn in_workflow(lines: &[&str], wanted: &str) -> bool {
    !wanted.is_empty()
        && lines.iter().any(|line| {
            *line == wanted
                || line.strip_prefix("run: ") == Some(wanted)
                || line.strip_prefix("uses: ") == Some(wanted)
        })
}

/// What the model names, and what is wrong with it.
#[derive(Default)]
struct Reading {
    threats: usize,
    tests: usize,
    ci_lines: usize,
    problems: Vec<String>,
}

/// Reads a threat model against the pin and the workflow, and says what is wrong with it.
fn check(model: &str, pin: &str, workflow: &str) -> Reading {
    let mut reading = Reading::default();
    let lines = lines_of(workflow, JOB);

    // The model as rows and as text: a fenced block is neither.
    let mut rows: Vec<Vec<&str>> = Vec::new();
    let mut spans: Vec<&str> = Vec::new();
    let mut fenced = false;
    for line in model.lines() {
        if line.trim_start().starts_with("```") {
            fenced = !fenced;
            continue;
        }
        if fenced {
            continue;
        }
        let row = cells(line);
        if row.is_empty() {
            spans.extend(code_spans(line));
        } else {
            spans.extend(row.iter().flat_map(|cell| code_spans(cell)));
            rows.push(row);
        }
    }

    for span in spans {
        if span.starts_with("tests::") {
            reading.tests += 1;
            if !held().all.contains(span) {
                reading
                    .problems
                    .push(format!("`{span}`: the test binary holds no such test"));
            } else if held().ignored.contains(span) {
                reading.problems.push(format!(
                    "`{span}`: it is ignored, so no run of the tests holds anything by it"
                ));
            }
        } else if let Some(wanted) = span.strip_prefix("ci: ") {
            reading.ci_lines += 1;
            if !in_workflow(&lines, wanted.trim()) {
                reading
                    .problems
                    .push(format!("`{span}`: no line of ci.yml is this"));
            }
        }
    }

    for letter in ['T', 'G', 'A'] {
        let mut seen = BTreeSet::new();
        for row in defined(&rows, letter) {
            if !seen.insert(row[0]) {
                reading
                    .problems
                    .push(format!("{}: the id is used twice", row[0]));
            }
        }
    }
    let threats: Vec<&str> = defined(&rows, 'T').iter().map(|row| row[0]).collect();
    // What can hold a threat: an accepted risk, and a gap that is not closed. A closed gap is
    // defined and holds nothing.
    let mut holding: Vec<&str> = defined(&rows, 'A').iter().map(|row| row[0]).collect();
    let mut closed = Vec::new();
    for row in defined(&rows, 'G') {
        let state = row[row.len() - 1];
        if begins(state, "closed") {
            closed.push(row[0]);
            continue;
        }
        holding.push(row[0]);
        if !begins(state, "open") {
            reading.problems.push(format!(
                "{}: its last cell says neither Open nor Closed",
                row[0]
            ));
        }
    }
    reading.threats = threats.len();

    for row in &rows {
        let (first, last) = (row[0], row[row.len() - 1]);
        if is_id(first, 'T') {
            let mut held_by_something = code_spans(last).iter().any(|span| {
                span.starts_with("tests::")
                    || span
                        .strip_prefix("ci: ")
                        .is_some_and(|text| !text.trim().is_empty())
            });
            for id in ids_in(last, 'G').into_iter().chain(ids_in(last, 'A')) {
                if holding.contains(&id) {
                    held_by_something = true;
                } else if !closed.contains(&id) {
                    reading.problems.push(format!(
                        "{first}: held by {id}, which the model does not define"
                    ));
                    held_by_something = true;
                }
            }
            if !held_by_something && !begins(last, "withdrawn") {
                reading.problems.push(format!(
                    "{first}: nothing holds it: no test, no line of CI, no open gap, no accepted risk"
                ));
            }
        } else if is_id(first, 'G') || is_id(first, 'A') {
            for id in row[1..].iter().flat_map(|cell| ids_in(cell, 'T')) {
                if !threats.contains(&id) {
                    reading.problems.push(format!(
                        "{first}: names {id}, which the model does not define"
                    ));
                }
            }
        }
    }

    let reviewed = rows
        .iter()
        .find(|row| row[0] == "Forge pin reviewed")
        .and_then(|row| row.get(1))
        .map(|cell| cell.trim_matches('`'));
    if reviewed != Some(pin) {
        reading.problems.push(format!(
            "the model was reviewed at Forge pin {reviewed:?}, and the pin is {pin}: read the model again and say so in it"
        ));
    }
    reading
}

/// What is wrong with the CI workflow, held to what the model says of its job (T-14, T-15): one
/// grant of rights, at the top, to read the contents and nothing else; no secret; no run in the
/// base repository's name for a fork's code; no step whose failure is let pass; one action, the
/// checkout, named by a commit id; and no checkout that keeps the token.
fn job_problems(workflow: &str) -> Vec<String> {
    let mut problems = Vec::new();
    // Each line without its comment, with its indentation.
    let plain: Vec<&str> = workflow
        .lines()
        .map(|line| line.split(" #").next().unwrap_or(line).trim_end())
        .filter(|line| !line.trim().is_empty() && !line.trim_start().starts_with('#'))
        .collect();

    let grants: Vec<usize> = (0..plain.len())
        .filter(|&at| plain[at].contains("permissions"))
        .collect();
    if grants.len() != 1 || plain[grants[0]] != "permissions:" {
        problems.push("the workflow does not grant rights exactly once, at the top".to_owned());
    } else {
        let granted: Vec<&str> = plain[grants[0] + 1..]
            .iter()
            .take_while(|line| line.starts_with(' '))
            .map(|line| line.trim())
            .collect();
        if granted != ["contents: read"] {
            problems.push(format!(
                "the workflow grants {granted:?}, not only `contents: read`"
            ));
        }
    }
    if plain.iter().any(|line| line.contains("secrets.")) {
        problems.push("the workflow uses a secret".to_owned());
    }
    if plain
        .iter()
        .any(|line| line.contains("pull_request_target"))
    {
        problems.push("the workflow runs on pull_request_target".to_owned());
    }
    if plain.iter().any(|line| line.contains("continue-on-error")) {
        problems.push("a step's failure is let pass".to_owned());
    }
    let lines = workflow_lines(workflow);
    let mut checkouts = 0;
    for line in lines.iter().filter(|line| line.contains("uses")) {
        let id = line.strip_prefix("uses: actions/checkout@").unwrap_or("");
        if id.len() == 40 && id.chars().all(|c| c.is_ascii_hexdigit()) {
            checkouts += 1;
        } else {
            problems.push(format!(
                "`{line}` is not the checkout action named by a commit id"
            ));
        }
    }
    let kept_out = lines
        .iter()
        .filter(|line| **line == "persist-credentials: false")
        .count();
    if checkouts == 0 || kept_out != checkouts {
        problems.push(format!(
            "{checkouts} checkouts, and {kept_out} of them leave the token out"
        ));
    }
    problems
}

fn workflow() -> String {
    fs::read_to_string(forge::root().join(".github/workflows/ci.yml"))
        .expect(".github/workflows/ci.yml is readable")
}

#[test]
fn the_model_names_only_what_exists() {
    let path = forge::root().join("agents/c14n/THREAT-MODEL.md");
    let model = fs::read_to_string(&path).expect("THREAT-MODEL.md is readable");
    let reading = check(&model, &forge::pin().commit, &workflow());
    assert!(
        reading.problems.is_empty(),
        "THREAT-MODEL.md:\n{}",
        reading.problems.join("\n")
    );
    // A model, or a checker, that names almost nothing would pass for the wrong reason.
    assert!(reading.threats >= 10, "only {} threats", reading.threats);
    assert!(reading.tests >= 10, "only {} tests named", reading.tests);
    assert!(
        reading.ci_lines >= 3,
        "only {} lines of CI named",
        reading.ci_lines
    );
    assert!(
        held().all.len() >= 20,
        "the test binary lists too few tests"
    );
}

#[test]
fn the_ci_job_is_as_the_model_says() {
    let problems = job_problems(&workflow());
    assert!(problems.is_empty(), "ci.yml:\n{}", problems.join("\n"));
}

/// The model says the crate has no verifying function (T-05). Its public functions are these
/// seven, and one more fails here until the model is read again.
#[test]
fn the_library_offers_only_these_functions() {
    let source = fs::read_to_string(forge::root().join("agents/c14n/src/lib.rs")).expect("lib.rs");
    let found: BTreeSet<&str> = source
        .lines()
        .map(str::trim_start)
        .filter(|line| line.starts_with("pub "))
        .filter_map(|line| line.split_once("fn "))
        .map(|(_, rest)| rest.split(['(', '<']).next().unwrap_or(rest).trim())
        .collect();
    let offered = BTreeSet::from([
        "canonical",
        "cause",
        "code",
        "digest",
        "offset",
        "read",
        "spec_hash",
    ]);
    assert_eq!(
        found, offered,
        "the public functions of lib.rs changed: read T-05 of the threat model again"
    );
}

/// A small model with nothing wrong: `{pin}` is replaced by the pin.
const SOUND: &str = "\
| Forge pin reviewed | `{pin}` |

| Id | Threat | Held by |
|---|---|---|
| T-01 | Disagreement | `tests::vectors::every_boundary_vector`, and G-01 |
| T-02 | A crate replaced | `ci: cargo test --locked` |
| T-03 | Forge cannot be reached | A-01 |
| T-04 | The fetched tree changed | G-02 |

| G-01 | No fuzz target | T-01 | Open |
| G-02 | The tests do not check the tree | T-04 | Open |
| A-01 | A fetch that fails stops every check | T-03 |
";

#[test]
fn a_model_broken_in_one_way_is_caught() {
    let pin = forge::pin().commit.as_str();
    let workflow = workflow();
    let sound = SOUND.replace("{pin}", pin);
    let reading = check(&sound, pin, &workflow);
    assert!(
        reading.problems.is_empty(),
        "the sound model: {:?}",
        reading.problems
    );
    assert_eq!(
        (reading.threats, reading.tests, reading.ci_lines),
        (4, 1, 1),
        "what the sound model names"
    );

    // Each change: what it shows, the text it replaces, the text it puts there, and a part of
    // the one problem it must give, or nothing where the changed model is still sound.
    let changes = [
        (
            "a test that does not exist",
            "every_boundary_vector",
            "every_boundary_vectr",
            Some("holds no such test"),
        ),
        (
            "a test that is ignored",
            "tests::vectors::every_boundary_vector",
            "tests::compare::agrees_with_forge_on_generated_documents_from_another_seed",
            Some("it is ignored"),
        ),
        (
            "a test that does not exist, behind a code span that holds a backtick",
            "| Disagreement | `tests::vectors::every_boundary_vector`",
            "| Disagreement (`` ` ``) | `tests::vectors::every_boundary_vectr`",
            Some("holds no such test"),
        ),
        (
            "a line that is not in the workflow",
            "cargo test --locked",
            "cargo test --locked --frozen",
            Some("no line of ci.yml is this"),
        ),
        (
            "a part of a line of the workflow",
            "cargo test --locked",
            "cargo test",
            Some("no line of ci.yml is this"),
        ),
        (
            "an empty line of CI",
            "`ci: cargo test --locked`",
            "`ci: `",
            Some("T-02: nothing holds it"),
        ),
        (
            "a threat that nothing holds",
            "| A-01 |\n",
            "| none |\n",
            Some("T-03: nothing holds it"),
        ),
        (
            "a threat that nothing holds, in a row without its last bar",
            "| A-01 |\n",
            "| none\n",
            Some("T-03: nothing holds it"),
        ),
        (
            "a threat held only by a gap that is closed",
            "| T-04 | Open |",
            "| T-04 | Closed 2026-12-14, commit 0000000 |",
            Some("T-04: nothing holds it"),
        ),
        (
            "a gap that says neither Open nor Closed",
            "| T-04 | Open |",
            "| T-04 | 2026-12-13 |",
            Some("G-02: its last cell says neither"),
        ),
        (
            "a gap that is not defined",
            "and G-01 |",
            "and G-09 |",
            Some("T-01: held by G-09"),
        ),
        (
            "an accepted risk that is not defined",
            "| Forge cannot be reached | A-01 |",
            "| Forge cannot be reached | A-07 |",
            Some("T-03: held by A-07"),
        ),
        (
            "a threat id used twice",
            "| T-02 | A crate replaced",
            "| T-01 | A crate replaced",
            Some("T-01: the id is used twice"),
        ),
        (
            "a gap that names a threat the model does not define",
            "| No fuzz target | T-01 |",
            "| No fuzz target | T-08 |",
            Some("G-01: names T-08"),
        ),
        (
            "another Forge pin than the one reviewed",
            pin,
            "0000000000000000000000000000000000000000",
            Some("read the model again"),
        ),
        (
            "a threat that is withdrawn, which nothing need hold",
            "| Forge cannot be reached | A-01 |",
            "| Forge cannot be reached | Withdrawn 2026-12-14: the fetch is gone |",
            None,
        ),
        (
            "a closed gap beside a test that still holds the threat",
            "| T-01 | Open |",
            "| T-01 | Closed 2026-12-14, commit 0000000 |",
            None,
        ),
    ];
    for (shows, from, to, problem) in changes {
        assert!(
            sound.contains(from),
            "{shows}: the sound model lacks {from:?}"
        );
        let reading = check(&sound.replacen(from, to, 1), pin, &workflow);
        match problem {
            Some(problem) => {
                assert_eq!(reading.problems.len(), 1, "{shows}: {:?}", reading.problems);
                assert!(
                    reading.problems[0].contains(problem),
                    "{shows}: {:?}",
                    reading.problems
                );
            }
            None => assert!(
                reading.problems.is_empty(),
                "{shows}: {:?}",
                reading.problems
            ),
        }
    }

    // A line of CI that the workflow holds only in a comment, only inside another command, or
    // only in another job.
    for (shows, from, to) in [
        (
            "the test step in a comment",
            "run: cargo test --locked",
            "run: true # cargo test --locked",
        ),
        (
            "the test step echoed, not run",
            "run: cargo test --locked",
            "run: echo \"cargo test --locked\"",
        ),
        (
            "the test step in another job, and not in the reader's",
            "run: cargo test --locked",
            "run: true\n\n  another:\n    steps:\n      - run: cargo test --locked",
        ),
    ] {
        assert!(workflow.contains(from), "{shows}: ci.yml lacks {from:?}");
        let reading = check(&sound, pin, &workflow.replacen(from, to, 1));
        assert_eq!(reading.problems.len(), 1, "{shows}: {:?}", reading.problems);
        assert!(
            reading.problems[0].contains("no line of ci.yml is this"),
            "{shows}: {:?}",
            reading.problems
        );
    }
}

#[test]
fn a_workflow_broken_in_one_way_is_caught() {
    let workflow = workflow();
    // Each change: what it shows, the text it replaces, and the text it puts there.
    let changes = [
        (
            "the job is given every right",
            "    runs-on: ubuntu-24.04\n",
            "    runs-on: ubuntu-24.04\n    permissions: write-all\n",
        ),
        (
            "the workflow is given every right",
            "permissions:\n  contents: read\n",
            "permissions: write-all\n",
        ),
        (
            "the workflow may also write",
            "  contents: read\n",
            "  contents: read\n  pull-requests: write\n",
        ),
        (
            "a step uses a secret",
            "run: cargo test --locked",
            "run: cargo test --locked\n        env:\n          TOKEN: ${{ secrets.TOKEN }}",
        ),
        (
            "a fork's code runs in this repository's name",
            "  pull_request:\n",
            "  pull_request_target:\n",
        ),
        (
            "the action is named by a tag that can move",
            "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
            "actions/checkout@v7",
        ),
        (
            "another action is used, which could keep a cache or an artifact",
            "      - name: Format\n",
            "      - uses: actions/cache@0000000000000000000000000000000000000000\n      - name: Format\n",
        ),
        (
            "the test step may fail and the job still pass",
            "run: cargo test --locked",
            "run: cargo test --locked\n        continue-on-error: true",
        ),
        (
            "the checkout keeps the token",
            "          persist-credentials: false\n",
            "          # persist-credentials: false\n",
        ),
    ];
    for (shows, from, to) in changes {
        assert!(workflow.contains(from), "{shows}: ci.yml lacks {from:?}");
        let problems = job_problems(&workflow.replacen(from, to, 1));
        assert!(!problems.is_empty(), "{shows}: not caught");
    }
}
