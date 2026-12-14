"""One whole run of the suite, recorded: for each scenario what the host gave the machine, what
the machine said and what the host read back, as the boot stage wrote it to its `out` folder.
The keys in it were made for that run and deleted at its end.

The judge's tests read these records as they are, and broken in one way at a time.
"""

import json
import pathlib

from tm import judge, report

HERE = pathlib.Path(__file__).resolve().parent


def records():
    """Every recorded scenario, read afresh, so a test may break its own copy."""
    return {path.stem: json.loads(path.read_text()) for path in sorted(HERE.glob("*.json"))}


def evidence(recorded):
    return {name: judge.Evidence.of(record) for name, record in recorded.items()}


def _fact(line):
    at = line.find(report.MARK)
    if at < 0:
        return None, None
    facts = report.read(line[at:].encode()).facts
    return (line[:at], dict(facts[0])) if facts else (None, None)


def each(record, where, change):
    """Applies `change` to every fact line of the record's console that holds `where`. `change`
    returns the fact to write in its place, a list of them, or None to remove the line."""
    out, hit = [], 0
    for line in record["console"].split("\n"):
        prefix, fact = _fact(line)
        if fact is None or any(fact.get(key) != value for key, value in where.items()):
            out.append(line)
            continue
        hit += 1
        new = change(fact)
        for one in ([] if new is None else new if isinstance(new, list) else [new]):
            out.append(prefix + report.MARK + " " + " ".join(f"{key}={value}" for key, value in one.items()))
    if not hit:
        raise AssertionError(f"no fact line of {record['scenario']} holds {where}")
    record["console"] = "\n".join(out)


def rewrite(record, where, **changes):
    """Sets keys in the fact lines that hold `where`."""
    each(record, where, lambda fact: {**fact, **changes})


def drop(record, **where):
    each(record, where, lambda fact: None)


def twice(record, **where):
    each(record, where, lambda fact: [fact, fact])


def say(record, text):
    """Adds a line at the end of the console."""
    record["console"] = record["console"].rstrip("\n") + "\n" + text + "\n"


def unsay(record, pattern, instead=None):
    """Removes the console lines that hold `pattern`, or puts `instead` in its place in them."""
    lines = record["console"].split("\n")
    if not any(pattern in line for line in lines):
        raise AssertionError(f"no line of {record['scenario']} holds {pattern!r}")
    if instead is None:
        lines = [line for line in lines if pattern not in line]
    else:
        lines = [line.replace(pattern, instead) for line in lines]
    record["console"] = "\n".join(lines)
