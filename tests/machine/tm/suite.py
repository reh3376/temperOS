"""The boot stage: the judge's own tests, then every scenario, then the verdicts.

It runs in a container with no privilege, no network and no private key (ADR-066).
"""

import concurrent.futures
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

from . import artefacts, checks, context, judge, machine, names, report
from .scenarios import SCENARIOS
from .work import Work

SHOWN = r"BdsDxe: failed|[Aa]ccess [Dd]enied|Kernel panic|Error loading"
# The fewest of the judge's own tests that a whole tests folder runs. It only grows.
OWN_TESTS = 79
# The disk the core image is put on. The image is as large as what the build made. A real disk is
# larger, and the first boot makes the node's own partition in the space behind the image.
CORE_DISK = 12 * 1024 ** 3


def say(text=""):
    print(text, flush=True)


def public_halves(work):
    """What the host computes from the certificates: each key's id, and the hash of the signature
    list that holds it alone."""
    owner = work.owner()
    return {name: {"key_id": artefacts.key_id(work.public / f"{name}.crt"),
                   "list_hash": artefacts.list_hash((work.public / f"{name}.der").read_bytes(), owner)}
            for name in ("own", "second")}


def signers(work, disk):
    """What the host says of a disk's boot files before it hands the disk over: for every EFI
    program under /EFI, who signed it, against each of our two certificates."""
    said = {}
    with tempfile.TemporaryDirectory() as scratch:
        program = pathlib.Path(scratch) / "program.efi"
        for path in artefacts.boot_files(disk):
            if path.upper().startswith("/EFI/") and path.lower().endswith(".efi"):
                artefacts.read_boot_file(disk, path, program)
                said[path] = {name: artefacts.signer(program, work.public / f"{name}.crt") for name in ("own", "second")}
    return said


def rotate(work, disk):
    """Puts in place of every boot file the copy the build stage signed with the second key."""
    with tempfile.TemporaryDirectory() as scratch:
        program = pathlib.Path(scratch) / "program.efi"
        for path in artefacts.boot_files(disk):
            if path.upper().startswith("/EFI/") and path.lower().endswith(".efi"):
                artefacts.read_boot_file(disk, path, program)
                ahead = work.standin / "rotated" / f"{hashlib.sha256(program.read_bytes()).hexdigest()}.efi"
                if not ahead.exists():
                    raise RuntimeError(f"no copy of {path} was signed ahead for the rotation")
                artefacts.write_boot_file(disk, ahead, path)


def command_lines(disk):
    """What the host reads from a disk's kernel images before it hands the disk over: for each
    unified kernel image under /EFI/Linux, the command line it carries, which is signed with it."""
    said = {}
    with tempfile.TemporaryDirectory() as scratch:
        program = pathlib.Path(scratch) / "program.efi"
        for path in artefacts.boot_files(disk):
            if path.upper().startswith("/EFI/LINUX/") and path.lower().endswith(".efi"):
                artefacts.read_boot_file(disk, path, program)
                said[path] = artefacts.section_text(program, ".cmdline")
    return said


def copy(source, target):
    subprocess.run(["cp", "--sparse=always", str(source), str(target)], check=True)


def prepare(work, scenario, folder):
    """Gives the scenario its own disk, key store and TPM, and returns the boot and what was given."""
    disk, store, tpm = folder / "disk.raw", folder / "vars.fd", folder / "tpm"
    if scenario.after:
        earlier = work.runs / scenario.after
        if not (earlier / "ended-with-power-off").exists():
            raise RuntimeError(f"{scenario.after}, which this carries on from, did not end with a power-off")
        copy(earlier / "disk.raw", disk)
        shutil.copyfile(work.stores / f"{scenario.store}.fd" if scenario.rotate else earlier / "vars.fd", store)
        if scenario.tpm == "kept":
            shutil.copytree(earlier / "tpm", tpm)
    elif scenario.disk.startswith("standin:"):
        copy(work.standin / f"{scenario.disk.removeprefix('standin:')}.raw", disk)
        os.truncate(disk, 4 * 1024 ** 3)
        shutil.copyfile(work.stores / f"{scenario.store}.fd", store)
    elif scenario.disk.startswith("core:"):
        copy(work.core / f"{scenario.disk.removeprefix('core:')}.raw", disk)
        os.truncate(disk, CORE_DISK)
        shutil.copyfile(work.stores / f"{scenario.store}.fd", store)
    else:
        copy(work.small / f"{scenario.disk}.raw", disk)
        shutil.copyfile(work.stores / f"{scenario.store}.fd", store)
    if scenario.tpm != "kept":
        machine.new_tpm(tpm)
    disks = [disk]
    if scenario.witness:
        copy(work.small / "witness.raw", folder / "witness.raw")
        disks.append(folder / "witness.raw")
    if scenario.rotate:
        rotate(work, disk)
    if scenario.word:
        word = folder / "scenario"
        word.write_text(scenario.word + "\n")
        artefacts.write_boot_file(disk, word, "/standin/scenario")
    given = {"disk": scenario.disk, "store": scenario.store, "tpm": scenario.tpm, "from": scenario.after,
             "witness": scenario.witness, "word": scenario.word, "files": signers(work, disk)}
    if scenario.disk.startswith("core:"):
        # What the build stage said of the image, and what the host itself reads from the disk.
        given["built"] = json.loads((work.core / f"{scenario.disk.removeprefix('core:')}.json").read_text())
        given["command_lines"] = command_lines(disk)
    return machine.Boot(tuple(disks), store, tpm, scenario.limit, scenario.may_reset, scenario.button), given


def read_back(folder):
    """What the host reads from the disk and the key store after the run."""
    disk = folder / "disk.raw"
    files = artefacts.boot_files(disk)
    log = ""
    if "/standin/agent.log" in files:
        artefacts.read_boot_file(disk, "/standin/agent.log", folder / "agent.log")
        log = (folder / "agent.log").read_text(errors="replace")
    return {"store": artefacts.read_store(folder / "vars.fd"), "boot_files": files, "agent_log": log,
            "header": artefacts.disk_header(disk)}


def run_scenario(work, scenario, public):
    folder = work.runs / scenario.name
    folder.mkdir(parents=True)
    record = {"scenario": scenario.name, "ending": "DRIVER", "detail": "", "resets": 0, "seconds": 0.0, "pressed": None,
              "given": {}, "left": {}, "public": public, "console": ""}
    try:
        boot, record["given"] = prepare(work, scenario, folder)
        run = machine.start(boot, folder)
        record.update(ending=run.ending.name, detail=run.detail, resets=run.resets, seconds=round(run.seconds, 1),
                      pressed=run.pressed, console=run.console.decode("utf-8", errors="replace"))
        record["left"] = read_back(folder)
        if run.ending is machine.Ending.POWER_OFF:
            (folder / "ended-with-power-off").touch()
    except (RuntimeError, OSError, subprocess.CalledProcessError, ValueError) as error:
        record.update(ending="DRIVER", detail=f"{record['detail']} {type(error).__name__}: {error}".strip())
    (work.out / f"{scenario.name}.json").write_text(json.dumps(record, indent=1) + "\n")
    for big in ("disk.raw", "witness.raw"):
        # A disk is kept only while a later scenario carries on from it.
        if not any(other.after == scenario.name for other in SCENARIOS):
            (folder / big).unlink(missing_ok=True)
    say(f"  {scenario.name}: {machine.Ending[record['ending']].value} after {record['seconds']:.0f} s"
        + (f", the power button pressed at {record['pressed']:.0f} s" if record["pressed"] is not None else "")
        + (f" ({record['detail']})" if record["ending"] != "POWER_OFF" else ""))
    return record


def run_all(work, public):
    """Runs every scenario, side by side as far as the processors go. A scenario that carries on
    from another runs after it."""
    side_by_side = max(1, (os.cpu_count() or 1) // machine.processors())
    records = {}
    with concurrent.futures.ThreadPoolExecutor(side_by_side) as pool:
        for wave in ([s for s in SCENARIOS if not s.after], [s for s in SCENARIOS if s.after]):
            for record in pool.map(lambda scenario: run_scenario(work, scenario, public), wave):
                records[record["scenario"]] = record
    return records


def own_tests():
    """The judge's own tests, run before anything is booted. True when all of them ran and passed:
    a test that was skipped, or a count below what the folder holds, is a failure."""
    found = unittest.defaultTestLoader.discover(str(names.HOME / "tests"), pattern="*.py", top_level_dir=str(names.HOME))
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=1).run(found)
    sound = result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses
    if result.testsRun < OWN_TESTS:
        say(f"PROBLEM {result.testsRun} of the judge's own tests ran, and there are at least {OWN_TESTS}")
    return sound and result.testsRun >= OWN_TESTS


def show(record):
    """The telling lines of a scenario's console, for whoever reads a failed run's log."""
    console = report.read(record["console"].encode())
    say(f"    {record['scenario']}: {record['ending'].lower()} {record['detail']}; given {json.dumps({k: v for k, v in record['given'].items() if k != 'files'})}")
    for path, who in record["given"].get("files", {}).items():
        say(f"      given {path}: {who}")
    for line in console.said(report.MARK + "|" + SHOWN)[-40:]:
        say("      " + line.strip()[:400])
    left = record["left"]
    if left:
        say(f"      left on the boot partition: {' '.join(left.get('boot_files', []))}")
        say(f"      left in the key store: {' '.join(sorted(variable['name'] for variable in left.get('store', [])))}")


def on_the_core_image(check):
    """True when the check reads the core image and no stand-in: every scenario in its roles is
    given a disk of the core image."""
    disks = {scenario.name: scenario.disk for scenario in SCENARIOS}
    return all(disks.get(name, "").startswith("core:") for _, name in check.uses)


def shows(outcomes, kvm):
    """What a run shows and on what, said at the end of every run, whatever its result."""
    lines = ["what this run shows, and on what:"]
    for criterion in sorted({outcome.check.criterion for outcome in outcomes}):
        mine = [outcome for outcome in outcomes if outcome.check.criterion == criterion]
        core = sum(on_the_core_image(outcome.check) for outcome in mine)
        on = "on stand-in images" if not core else f"{core} of them on the core image and the others on stand-in images,"
        lines.append(f"  exit criterion {criterion}: {sum(outcome.ok for outcome in mine)} of {len(mine)} checks hold, {on} "
                     f"signed with a throwaway key, in a virtual machine {'with hardware virtualisation' if kvm else 'that is emulated'}")
    lines.append("  This is preparation. An exit criterion is met only by a recorded run on the bench (ADR-066).")
    return lines


def main(folder, require_kvm=False):
    work = Work(pathlib.Path(folder))
    began = time.monotonic()
    kvm = machine.has_kvm()
    say(f"boot stage: hardware virtualisation {'is used' if kvm else 'is absent, so the machine is emulated'}")
    if require_kvm and not kvm:
        say("PROBLEM --require-kvm was given and /dev/kvm cannot be opened")
        return 1
    if work.keys.exists() or list(work.root.rglob("*.key")):
        say("PROBLEM a private key is in the work folder of the boot stage")
        return 1
    if not sys.stdin.isatty():
        context.WORKFLOW = sys.stdin.read() or None

    say("the judge's own tests:")
    if not own_tests():
        say("PROBLEM the judge's own tests did not all pass, so nothing is booted")
        return 1

    public = public_halves(work)
    say(f"scenarios ({len(SCENARIOS)}):")
    records = run_all(work, public)
    evidence = {name: judge.Evidence.of(record) for name, record in records.items()}
    outcomes = judge.judge(checks.CHECKS, evidence)

    say()
    say("checks, each with its controls:")
    unsound = set()
    for outcome in outcomes:
        check = outcome.check
        say(f"  {'ok      ' if outcome.ok else 'PROBLEMS'} {check.id}: {check.statement}")
        for problem in outcome.problems:
            say(f"           [{problem.code}] {problem.text}")
            unsound.update(scenario for _, scenario in check.uses)
        for control, codes in outcome.controls:
            swapped = ", ".join(scenario for _, scenario in control.swap)
            if control.must_report in codes:
                say(f"           control, {control.shows} ({swapped}): reports {control.must_report}, as it must")
            else:
                say(f"           CONTROL PASSED, {control.shows} ({swapped}): it must report {control.must_report} and reported {list(codes) or 'nothing'}")
                unsound.update(scenario for _, scenario in control.swap)
    failed = [outcome.check.id for outcome in outcomes if not outcome.ok]
    (work.out / "verdicts.json").write_text(json.dumps(
        [{"check": outcome.check.id, "criterion": outcome.check.criterion, "ok": outcome.ok,
          "problems": [[problem.code, problem.text] for problem in outcome.problems],
          "controls": [[control.shows, control.must_report, list(codes)] for control, codes in outcome.controls]}
         for outcome in outcomes], indent=1) + "\n")
    if unsound:
        say()
        say("the runs behind the problems:")
        for name in sorted(unsound):
            if name in records:
                show(records[name])

    say()
    for line in shows(outcomes, kvm):
        say(line)
    say(f"boot stage done in {time.monotonic() - began:.0f} s: "
        + ("no problems" if not failed else f"PROBLEMS in {len(failed)} of {len(outcomes)} checks: {', '.join(failed)}"))
    return 1 if failed else 0
