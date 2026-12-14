"""The judge: what a check is, what it is given, and how its verdict is reached.

The judge runs outside the machine, on what the machine said and on what the host itself gave it
and read back from it. It never trusts a pass it cannot fail: every check carries at least one
control, a run on which it must report one named problem (ADR-066, L2). There are two results,
no problems and problems. Nothing is skipped (L3).

The checks themselves are in `checks.py`.
"""

import dataclasses

from . import artefacts, report

FIRST = "/EFI/BOOT/BOOTX64.EFI"


@dataclasses.dataclass(frozen=True)
class Problem:
    """One thing wrong. The code is what a control names; the text is for a person."""
    code: str
    text: str


@dataclasses.dataclass(frozen=True)
class Evidence:
    """One scenario's run: how it ended, what the console said, what the host gave the machine
    (`given`), what the host read back afterwards (`left`), and the public halves of the keys."""
    scenario: str
    ending: str
    detail: str
    resets: int
    console: report.Console
    given: dict
    left: dict
    public: dict

    @classmethod
    def of(cls, record):
        return cls(record["scenario"], record["ending"], record["detail"], record["resets"],
                   report.read(record["console"].encode()), record["given"], record["left"], record["public"])


@dataclasses.dataclass(frozen=True)
class Control:
    """A run on which the check must report the problem named. `swap` puts other scenarios in
    the check's roles."""
    swap: tuple
    must_report: str
    shows: str


@dataclasses.dataclass(frozen=True)
class Check:
    id: str
    criterion: int
    statement: str
    function: object
    uses: tuple
    controls: tuple

    def __post_init__(self):
        if not self.controls:
            raise ValueError(f"{self.id}: a check with no control cannot be shown to fail")
        roles = {role for role, _ in self.uses}
        for control in self.controls:
            if not control.must_report or not {role for role, _ in control.swap} <= roles:
                raise ValueError(f"{self.id}: a control names a problem, and swaps only the check's own roles")


ENDINGS = {"RESET": "reset", "LIMIT": "limit", "DRIVER": "driver"}


def verdict(check, uses, evidence):
    """The problems of one check on the scenarios given for its roles.

    The check's own function is called only when every run it reads ended with the machine
    powering itself off. A run that ended any other way is a problem and nothing more is read
    from it, so no verdict function ever sees one (L1)."""
    problems, runs = [], {}
    for role, scenario in uses:
        run = evidence.get(scenario)
        if run is None:
            problems.append(Problem("no-run", f"{scenario} did not run"))
        elif run.ending != "POWER_OFF":
            problems.append(Problem(ENDINGS.get(run.ending, "driver"),
                                    f"{scenario} did not end with a power-off: {run.ending.lower()}, {run.detail}"))
        else:
            if run.console.malformed:
                problems.append(Problem("malformed", f"{scenario}: {len(run.console.malformed)} fact lines cannot be read, "
                                                     f"the first: {run.console.malformed[0][:120]!r}"))
            runs[role] = run
    if len(runs) != len(uses):
        return problems
    return problems + check.function(runs)


@dataclasses.dataclass(frozen=True)
class Outcome:
    """A check's verdict, and for each of its controls the codes the check reported on it."""
    check: Check
    problems: tuple
    controls: tuple

    def failed_controls(self):
        return [control for control, codes in self.controls if control.must_report not in codes]

    @property
    def ok(self):
        return not self.problems and not self.failed_controls()


def judge(checks, evidence):
    outcomes = []
    for check in checks:
        problems = verdict(check, check.uses, evidence)
        controls = []
        for control in check.controls:
            swapped = dict(control.swap)
            uses = tuple((role, swapped.get(role, scenario)) for role, scenario in check.uses)
            controls.append((control, tuple(problem.code for problem in verdict(check, uses, evidence))))
        outcomes.append(Outcome(check, tuple(problems), tuple(controls)))
    return outcomes


# What the checks are built from. Each returns the problems it finds.

def one(run, problems, **wanted):
    """The one fact that holds these values, or nothing and a problem."""
    found = run.console.where(**wanted)
    if len(found) == 1:
        return found[0]
    what = " ".join(f"{key}={value}" for key, value in wanted.items())
    problems.append(Problem("no-report" if not found else "many-reports",
                            f"{run.scenario}: {len(found)} fact lines with {what}, not one"))
    return None


def stated(run, wanted, key="own"):
    """Holds what the host said of the boot files before the run: each path's signer, as
    `artefacts.signer` words it, against one of our certificates."""
    problems = []
    files = run.given.get("files", {})
    for path, word in wanted.items():
        is_signed = files.get(path, {}).get(key, "absent")
        if is_signed != word:
            problems.append(Problem("not-as-stated", f"{run.scenario}: {path} is {is_signed} by the {key} key, and the check is for {word}"))
    return problems


def enforcing(who, fact):
    problems = []
    if fact.get("secureboot") != "1":
        problems.append(Problem("secure-boot-off", f"{who}: Secure Boot is not enforcing (secureboot={fact.get('secureboot')})"))
    if fact.get("setupmode") != "0":
        problems.append(Problem("setup-mode", f"{who}: the firmware is in Setup Mode (setupmode={fact.get('setupmode')})"))
    return problems


def ids(keys):
    return {word for word in keys.get("ids", "").split(",") if word and word != "none"}


def trusted(who, keys, key_id):
    """The kernel trusts one key from the firmware, and it is the one expected: its platform key
    ring holds exactly one key, its machine key ring none, and no Mok variable exists."""
    problems = []
    if keys.get("platform") != "1":
        problems.append(Problem("platform-ring", f"{who}: the kernel's platform key ring holds {keys.get('platform')} keys, not one"))
    if keys.get("machine") != "0":
        problems.append(Problem("machine-ring", f"{who}: the kernel's machine key ring holds {keys.get('machine')} keys, not none"))
    if keys.get("mok") != "none":
        problems.append(Problem("mok-variable", f"{who}: the firmware holds {keys.get('mok')}"))
    if key_id not in ids(keys):
        problems.append(Problem("our-key-absent", f"{who}: the kernel holds no key with the id {key_id}"))
    return problems


def guest_hashes(who, fact, pk, kek, db):
    """What the guest read of PK, KEK and db is what the host computes for the certificates."""
    problems = []
    for name, key in (("pk", pk), ("kek", kek), ("db", db)):
        if fact.get(name) != key["list_hash"]:
            problems.append(Problem("key-store-hash", f"{who}: the guest's {name} is not the one certificate expected"))
    return problems


def store_left(run, pk, kek, db):
    """The host's own read of the whole variable store after the run."""
    problems = []
    variables = run.left.get("store") or []
    held = {(variable["name"], variable["guid"]): variable["sha256"] for variable in variables}
    for name, guid, key in (("PK", artefacts.GLOBAL, pk), ("KEK", artefacts.GLOBAL, kek), ("db", artefacts.IMAGE_SECURITY, db)):
        if held.get((name, guid)) != key["list_hash"]:
            problems.append(Problem("store-changed", f"{run.scenario}: after the run, {name} does not hold the one certificate expected"))
    for name, guid in held:
        if guid == artefacts.SHIM or name.startswith("Mok"):
            problems.append(Problem("mok-variable", f"{run.scenario}: after the run, the store holds {name}"))
        elif guid == artefacts.IMAGE_SECURITY and name not in ("db", "dbx"):
            problems.append(Problem("unexpected-trust-variable", f"{run.scenario}: after the run, the store holds {name}"))
    return problems


def ended_by_itself(run, role):
    if run.console.where(role=role, phase="end", end="poweroff"):
        return []
    return [Problem("no-end-line", f"{run.scenario}: the {role} did not say it was powering off")]
