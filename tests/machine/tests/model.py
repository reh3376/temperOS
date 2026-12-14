"""The threat model beside the test machine (`THREAT-MODEL.md`) is held to the code, as the
reader's is by `agents/c14n/src/tests/model.rs`, in this component's own language.

- Every test it names is one the test loader finds and runs. `tests::module::name` is the test
  `test_name` in `tests/module.py`.
- Every line of CI it names is a whole line of the workflow, comments aside.
- Every threat is held by a test, a line of CI, an open gap or an accepted risk that the model
  defines, or says it is withdrawn.
- The snapshot it was reviewed at is the one in `workshop.pin`.
- It has the template's sections, and every threat has one score, the same in its row and in the
  appendix beside its vector.

The model is read as GitHub draws it. A checker that found nothing to check would pass for the
wrong reason, so the model's size is checked too, and so is the checker: a model broken in one
way is caught. What this does not show: that a named test can fail for the reason the model
gives. It catches a model and its code drifting apart, and the person who reviews a change is the
check on the rest.
"""

import re
import unittest

from tm import context, names

SECTIONS = ("## Conclusions", "## 1. Scope", "## 2. What", "## 3. The picture", "## 4. Interfaces",
            "## 5. Code that is not written here", "## 6. Threats", "## 7. Gaps", "## 8. Accepted risks",
            "## 9. What a user", "## 10. What was observed", "## 11. Security issues found", "## 12. Changes",
            "## Appendix: the CVSS 4.0 vectors")


def held():
    """The tests the loader finds, as the model names them, and those among them that would not run."""
    found, ignored = set(), set()

    def walk(suite):
        for test in suite:
            if isinstance(test, unittest.TestSuite):
                walk(test)
                continue
            module, _, method = test.id().rsplit(".", 2)
            if not module.startswith("tests.") or not method.startswith("test_"):
                continue
            name = f"tests::{module.removeprefix('tests.')}::{method.removeprefix('test_')}"
            found.add(name)
            if getattr(type(test), "__unittest_skip__", False) or getattr(getattr(test, method), "__unittest_skip__", False):
                ignored.add(name)
    walk(unittest.defaultTestLoader.discover(str(names.HOME / "tests"), pattern="*.py", top_level_dir=str(names.HOME)))
    return found, ignored


def code_spans(text):
    """The code spans of a line or a cell, as Markdown reads them: a run of backticks opens a
    span, and the next run of the same length closes it."""
    spans, at = [], 0
    run = lambda where: len(text[where:]) - len(text[where:].lstrip("`"))  # noqa: E731
    while at < len(text):
        if text[at] != "`":
            at += 1
            continue
        opened = run(at)
        start = seek = at + opened
        close = None
        while seek < len(text) and close is None:
            if text[seek] == "`":
                length = run(seek)
                if length == opened:
                    close = seek
                seek += length
            else:
                seek += 1
        if close is None:
            at = start
        else:
            spans.append(text[start:close].strip())
            at = close + opened
    return spans


def cells(line):
    """The cells of a table row as GitHub reads one. Nothing for a line with no bar."""
    line = line.strip()
    if "|" not in line:
        return []
    return [cell.strip() for cell in line.removeprefix("|").removesuffix("|").split("|")]


def is_id(word, letter):
    return re.fullmatch(rf"{letter}-[0-9]+", word) is not None


def ids_in(text, letter):
    return [word for word in re.split(r"[^A-Za-z0-9-]", text) if is_id(word, letter)]


def defined(rows, letter):
    return [row for row in rows if is_id(row[0], letter)]


def workflow_lines(workflow):
    """The workflow's lines without their comments and without the dash of a list item."""
    lines = []
    for line in workflow.split("\n"):
        line = line.split(" #")[0].strip()
        if line and not line.startswith("#"):
            lines.append(line.removeprefix("- ").strip())
    return lines


JOB = "machine"


def lines_of(workflow, job):
    """The workflow's lines without those of any job but `job`. Two jobs can hold the same words,
    so a line that the model names stands in the test machine's own job or at the top of the workflow."""
    lines, in_jobs, another = [], False, False
    for line in workflow.split("\n"):
        text = line.split(" #")[0].strip()
        if not text or text.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            in_jobs, another = text == "jobs:", False
        elif in_jobs and indent == 2:
            another = text != f"{job}:"
        if not another:
            lines.append(text.removeprefix("- ").strip())
    return lines


def in_workflow(lines, wanted):
    return bool(wanted) and any(line in (wanted, f"run: {wanted}", f"uses: {wanted}") for line in lines)


def read(model):
    """The model as table rows and as code spans. A fenced block is neither."""
    rows, spans, fenced = [], [], False
    for line in model.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            row = cells(line)
            if row:
                rows.append(row)
                spans += [span for cell in row for span in code_spans(cell)]
            else:
                spans += code_spans(line)
    return rows, spans


def check(model, snapshot, workflow, tests):
    """What the model names, and what is wrong with it: (threats, tests named, CI lines named, problems)."""
    (found, ignored), lines = tests, lines_of(workflow, JOB)
    rows, spans = read(model)
    problems, named, ci_lines = [], 0, 0
    for span in spans:
        if span.startswith("tests::"):
            named += 1
            if span not in found:
                problems.append(f"`{span}`: the loader finds no such test")
            elif span in ignored:
                problems.append(f"`{span}`: it would not run, so no run of the tests holds anything by it")
        elif span.startswith("ci: "):
            ci_lines += 1
            if not in_workflow(lines, span.removeprefix("ci: ").strip()):
                problems.append(f"`{span}`: no line of ci.yml is this")

    for letter in "TGA":
        seen = set()
        for row in defined(rows, letter):
            if row[0] in seen:
                problems.append(f"{row[0]}: the id is used twice")
            seen.add(row[0])
    threats = [row[0] for row in defined(rows, "T")]
    # What can hold a threat: an accepted risk, and a gap that is not closed.
    holding, closed = [row[0] for row in defined(rows, "A")], []
    for row in defined(rows, "G"):
        state = row[-1].lower()
        if state.startswith("closed"):
            closed.append(row[0])
            continue
        holding.append(row[0])
        if not state.startswith("open"):
            problems.append(f"{row[0]}: its last cell says neither Open nor Closed")

    for row in rows:
        first, last = row[0], row[-1]
        if is_id(first, "T"):
            is_held = any(span.startswith("tests::") or (span.startswith("ci: ") and span.removeprefix("ci: ").strip())
                          for span in code_spans(last))
            for word in ids_in(last, "G") + ids_in(last, "A"):
                if word in holding:
                    is_held = True
                elif word not in closed:
                    problems.append(f"{first}: held by {word}, which the model does not define")
                    is_held = True
            if not is_held and not last.lower().startswith("withdrawn"):
                problems.append(f"{first}: nothing holds it: no test, no line of CI, no open gap, no accepted risk")
        elif is_id(first, "G") or is_id(first, "A"):
            for word in [word for cell in row[1:] for word in ids_in(cell, "T")]:
                if word not in threats:
                    problems.append(f"{first}: names {word}, which the model does not define")

    reviewed = [row[1].strip("`") for row in rows if row[0] == "Snapshot reviewed" and len(row) > 1]
    if reviewed != [snapshot]:
        problems.append(f"the model was reviewed at the snapshot {reviewed}, and the pin is {snapshot}: read the model again and say so in it")
    return len(threats), named, ci_lines, problems


def scores(model):
    """Each threat's score where it is defined, and its score and vector in the appendix."""
    rows, _ = read(model)
    in_rows = {row[0]: row[2] for row in defined(rows, "T") if len(row) == 5}
    in_appendix = {row[1]: (row[0], row[2].strip("`")) for row in rows if len(row) == 3 and is_id(row[1], "T")}
    return in_rows, in_appendix


SOUND = """
| Snapshot reviewed | `{snapshot}` |

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-01 | A reset counted as a power-off | 6.3 Medium | The ending | `tests::machine::only_the_guest_powering_itself_off_is_a_power_off` |
| T-02 | The job changed | 6.3 Medium | A test | `ci: tests/machine/run --require-kvm` |
| T-03 | An image that lies | 6.9 Medium | Nothing | A-01 |
| T-04 | A console without end | 6.9 Medium | A limit | G-01 |
| T-05 | Gone | 2.1 Low | Nothing | Withdrawn 2026-12-13: it no longer applies |

| G-01 | No size limit | T-04 | 2026-12-13 | Open |
| G-02 | A gap that was closed | T-04 | 2026-12-13 | Closed 2026-12-13, commit 0000000 |

| A-01 | An image built to deceive | It is ours | T-03 |
"""


class Model(unittest.TestCase):
    def test_the_model_names_only_what_exists(self):
        model = (names.HOME / "THREAT-MODEL.md").read_text()
        threats, named, ci_lines, problems = check(model, names.PINS["snapshot"], context.workflow(), held())
        self.assertEqual(problems, [])
        # A model the checker found nothing in would pass too.
        self.assertGreaterEqual(threats, 30)
        self.assertGreaterEqual(named, 40)
        self.assertGreaterEqual(ci_lines, 4)

    def test_the_model_has_the_templates_sections_and_one_score_for_every_threat(self):
        model = (names.HOME / "THREAT-MODEL.md").read_text()
        headings = [line for line in model.split("\n") if line.startswith("## ")]
        self.assertEqual(len(headings), len(SECTIONS))
        for heading, section in zip(headings, SECTIONS):
            self.assertTrue(heading.startswith(section), f"{heading!r} is where {section!r} belongs")
        in_rows, in_appendix = scores(model)
        self.assertGreaterEqual(len(in_rows), 30)
        self.assertEqual(sorted(in_rows), sorted(in_appendix))
        for threat, score in in_rows.items():
            self.assertRegex(score, r"^(10\.0|[0-9]\.[0-9]) (Low|Medium|High|Critical)$", threat)
            self.assertEqual(in_appendix[threat][0], score, threat)
            self.assertRegex(in_appendix[threat][1], r"^CVSS:4\.0/AV:[NALP]/AC:[LH]/AT:[NP]/PR:[NLH]/UI:[NPA]/VC:[HLN]/VI:[HLN]/VA:[HLN]/SC:[HLN]/SI:[HLN]/SA:[HLN]$", threat)
        self.assertNotIn("OBSERVED-", model)
        self.assertNotIn("APPENDIX-", model)

    def test_a_model_broken_in_one_way_is_caught(self):
        snapshot, workflow, tests = "20261212T000000Z", context.workflow(), held()
        sound = SOUND.replace("{snapshot}", snapshot)
        self.assertEqual(check(sound, snapshot, workflow, tests), (5, 1, 1, []))
        changes = (
            ("a test that does not exist", "only_the_guest_powering_itself_off_is_a_power_off", "a_reset_is_a_pass", "the loader finds no such test"),
            ("a test named by its class", "tests::machine::only", "tests::machine::Machine::test_only", "the loader finds no such test"),
            ("a module that does not exist", "tests::machine::", "tests::engine::", "the loader finds no such test"),
            ("a line of CI without its flag", "`ci: tests/machine/run --require-kvm`", "`ci: tests/machine/run`", "no line of ci.yml is this"),
            ("a line of CI that is part of one", "`ci: tests/machine/run --require-kvm`", "`ci: persist-credentials`", "no line of ci.yml is this"),
            ("a threat held by a risk nobody defined", "| Nothing | A-01 |", "| Nothing | A-02 |", "T-03: held by A-02, which the model does not define"),
            ("a threat held by words", "| Nothing | A-01 |", "| Nothing | The reviewer |", "T-03: nothing holds it"),
            ("a threat held by a closed gap", "| A limit | G-01 |", "| A limit | G-02 |", "T-04: nothing holds it"),
            ("a threat held by an empty line of CI", "`ci: tests/machine/run --require-kvm`", "`ci: `", "T-02: nothing holds it"),
            ("an id used twice", "| T-02 | The job changed", "| T-01 | The job changed", "T-01: the id is used twice"),
            ("a gap in no state", "| 2026-12-13 | Open |", "| 2026-12-13 | Soon |", "G-01: its last cell says neither Open nor Closed"),
            ("a gap that names a threat nobody defined", "| No size limit | T-04 |", "| No size limit | T-40 |", "G-01: names T-40"),
            ("a risk that names a threat nobody defined", "| It is ours | T-03 |", "| It is ours | T-30 |", "A-01: names T-30"),
            ("a model reviewed at another snapshot", f"`{snapshot}`", "`20261101T000000Z`", "the model was reviewed at the snapshot"),
            ("a model that names no snapshot", "| Snapshot reviewed |", "| Snapshot |", "the model was reviewed at the snapshot"),
        )
        for shows, old, new, problem in changes:
            self.assertEqual(sound.count(old), 1, shows)
            found = check(sound.replace(old, new), snapshot, workflow, tests)[3]
            self.assertEqual(len(found), 1, f"{shows}: {found}")
            self.assertIn(problem, found[0], shows)
        # A test that is named and would not run holds nothing.
        named = "tests::machine::only_the_guest_powering_itself_off_is_a_power_off"
        self.assertIn("it would not run", check(sound, snapshot, workflow, (tests[0], {named}))[3][0])
        # And the workflow, changed under a sound model.
        broken = workflow.replace("tests/machine/run --require-kvm", "tests/machine/run")
        self.assertIn("no line of ci.yml is this", check(sound, snapshot, broken, tests)[3][0])
        # A line that only another job holds is not this job's.
        self.assertEqual(workflow.count("\n  machine:\n"), 1)
        moved = workflow.replace("\n  machine:\n", "\n  engine:\n")
        self.assertIn("no line of ci.yml is this", check(sound, snapshot, moved, tests)[3][0])

    def test_markdown_is_read_as_github_draws_it(self):
        self.assertEqual(code_spans("a `one` and ``two ` inside`` and `open"), ["one", "two ` inside"])
        self.assertEqual(cells("| a | `b` | c |"), ["a", "`b`", "c"])
        self.assertEqual(cells("a | b"), ["a", "b"])
        self.assertEqual(cells("no bar here"), [])
        self.assertEqual(ids_in("G-01, A-2 and T-3; not G-, GG-1 or g-1", "G"), ["G-01"])
        rows, spans = read("```\n| T-99 | `tests::x::y` |\n```\n| T-01 | `tests::a::b` |\n")
        self.assertEqual((rows, spans), ([["T-01", "`tests::a::b`"]], ["tests::a::b"]))
        self.assertEqual(workflow_lines("jobs: # all\n  # a comment\n      - run: x --y\n"), ["jobs:", "run: x --y"])
        self.assertTrue(in_workflow(["run: x --y"], "x --y") and not in_workflow(["run: x --y"], "x") and not in_workflow(["run: x"], ""))
        two_jobs = "on: push\njobs:\n  a:\n    steps:\n      - run: x\n  # b\n  b:\n    steps:\n      - run: y # z\npermissions:\n  contents: read\n"
        self.assertEqual(lines_of(two_jobs, "b"), ["on: push", "jobs:", "b:", "steps:", "run: y", "permissions:", "contents: read"])
        self.assertEqual(lines_of(two_jobs, "c"), ["on: push", "jobs:", "permissions:", "contents: read"])
