"""Laws of the test machine that can be held by reading it (ADR-066): who signs, what a boot is
told, where a private key may be, and that every check and every scenario is used.
"""

import base64
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import tempfile
import unittest
from unittest import mock

from tm import build, checks, judge, names, suite
from tm.scenarios import CORE_SAID_ALL, SCENARIOS
from tm.work import Work

from .recorded import evidence, records

HOME = names.HOME
SIGNING = (r"\bsbsign\b", r"\bkmodsign\b", r"\bsbattach\b", r"\bpesign\b", r"\bsign-file\b", r"\bsbvarsign\b",
           r"private-key", r"--signtool", r"SecureBootKey", r"SecureBootCertificate", r"VerityKey", r"openssl (dgst|cms|smime|pkeyutl)")
UNITS = ("standin-agent", "standin-crash", "standin-driver", "standin-report")


def ours():
    """Every file of the test machine that is run or read when it runs: not its tests, not its documents."""
    found = []
    for path in sorted(HOME.rglob("*")):
        inside = path.relative_to(HOME).parts
        if path.is_file() and not path.is_symlink() and inside[0] != "tests" and "__pycache__" not in inside and path.suffix != ".md":
            found.append(path)
    return found


def went_on(*_):
    raise AssertionError("the stage went on after what it must refuse")


@contextlib.contextmanager
def nothing_after_a_refusal():
    """A stage whose next steps fail the test. Without this a refusal that is gone would start the
    judge's own tests inside themselves, wait for the workflow on standard input, or begin a build."""
    with mock.patch.object(suite, "own_tests", went_on), mock.patch.object(suite.sys, "stdin", io.StringIO("")), \
            mock.patch.object(build, "make_key", went_on):
        yield


def made_up_key():
    """Text shaped like a private key in PEM. It is random bytes, and no key."""
    body = base64.encodebytes(os.urandom(1200)).decode()
    return "-----BEGIN " + "PRIVATE KEY-----\n" + body + "-----END " + "PRIVATE KEY-----\n"


class Laws(unittest.TestCase):
    def test_only_the_signing_module_starts_a_signing_tool(self):
        files = ours()
        self.assertGreaterEqual(len(files), 30)
        for path in files:
            text = path.read_text(errors="replace")
            for tool in SIGNING:
                found = re.search(tool, text)
                if path == HOME / "tm" / "sign.py":
                    continue
                self.assertIsNone(found, f"{path.relative_to(HOME)} names {tool}")
        sign = (HOME / "tm" / "sign.py").read_text()
        self.assertEqual(re.findall(r"^def (\w+)", sign, re.M), ["boot_file", "module"])
        self.assertEqual(len(re.findall(r'\["sbsign"', sign)), 1)
        self.assertEqual(len(re.findall(r'\["kmodsign"', sign)), 1)
        # mkosi signs nothing: it builds unsigned boot files, and the signing module signs them.
        definition = (HOME / "standin" / "mkosi.conf").read_text()
        for line in ("SecureBoot=no", "SignExpectedPcr=no", "UnifiedKernelImages=unsigned"):
            self.assertIn(f"\n{line}\n", definition)

    def test_no_test_is_skipped(self):
        # The ways unittest has of not running a test, or of letting one fail. A test left out at
        # run time fails the run too: the boot stage counts what ran.
        ways = ("@unittest.sk" + "ip", "sk" + "ipTest", "sk" + "ipIf", "sk" + "ipUnless", "Sk" + "ipTest",
                "expected" + "Failure", "def load" + "_tests")
        sources = sorted((HOME / "tests").rglob("*.py"))
        self.assertGreaterEqual(len(sources), 10)
        for path in sources:
            text = path.read_text()
            for way in ways:
                self.assertFalse(way in text, f"{path.name} holds {way}")
        counted = "not result.sk" + "ipped and not result.expected" + "Failures"
        self.assertTrue(counted in (HOME / "tm" / "suite.py").read_text(), "the boot stage counts what did not run")

    def test_a_private_key_left_in_the_work_folder_is_found(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Work(pathlib.Path(folder))
            work.keys.mkdir()
            (work.root / "small").mkdir()
            key = made_up_key()
            (work.keys / "own.key").write_text(key)
            marks = build.private_marks(work)
            raw = base64.b64decode("".join(key.splitlines()[1:-1]))
            # As text, as the bytes the text encodes, and across the edge of what is read at once.
            (work.root / "small" / "as-text.log").write_text("mkosi said:\n" + key)
            (work.root / "small" / "as-bytes.raw").write_bytes(b"\0" * 4096 + raw + b"\0" * 4096)
            with open(work.root / "small" / "across-the-edge.raw", "wb") as disk:
                disk.seek(32 * 1024 * 1024 - 40)
                disk.write(raw)
            (work.root / "small" / "clean.raw").write_bytes(os.urandom(8192))
            found = [path.name for path in build.files_holding(work.root / "small", marks)]
            self.assertEqual(found, ["across-the-edge.raw", "as-bytes.raw", "as-text.log"])

    def test_the_boot_stage_refuses_a_work_folder_that_holds_a_private_key(self):
        for name in ("keys/own.key", "small/left.key", "keys"):
            with tempfile.TemporaryDirectory() as folder:
                path = pathlib.Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if name == "keys":
                    path.mkdir()
                else:
                    path.write_text("x")
                said = io.StringIO()
                with contextlib.redirect_stdout(said), nothing_after_a_refusal():
                    self.assertEqual(suite.main(folder), 1)
                self.assertIn("PROBLEM a private key is in the work folder", said.getvalue())
                self.assertNotIn("scenarios", said.getvalue())

    def test_the_build_stage_starts_from_an_empty_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            (pathlib.Path(folder) / "left-from-another-run").write_text("x")
            said = io.StringIO()
            with contextlib.redirect_stdout(said), nothing_after_a_refusal():
                self.assertEqual(build.main(folder), 1)
            self.assertIn("is not empty", said.getvalue())
            self.assertEqual(sorted(os.listdir(folder)), ["left-from-another-run"])

    def test_a_missing_kvm_is_a_problem_where_it_is_required(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(suite.machine, "has_kvm", return_value=False):
            said = io.StringIO()
            with contextlib.redirect_stdout(said), nothing_after_a_refusal():
                self.assertEqual(suite.main(folder, require_kvm=True), 1)
            self.assertIn("PROBLEM --require-kvm was given", said.getvalue())
            self.assertNotIn("scenarios", said.getvalue())

    def test_every_run_says_it_is_preparation(self):
        outcomes = judge.judge(checks.CHECKS, evidence(records()))
        for kvm, where in ((False, "that is emulated"), (True, "with hardware virtualisation")):
            lines = suite.shows(outcomes, kvm)
            self.assertEqual(len(lines), 6)
            self.assertEqual(lines[-1], "  This is preparation. An exit criterion is met only by a recorded run on the bench (ADR-066).")
            for criterion, line in enumerate(lines[1:5], start=1):
                # A line says which of its checks read the core image. Every other one reads a stand-in.
                core = [check.id for check in checks.CHECKS if check.criterion == criterion and suite.on_the_core_image(check)]
                on = f"{len(core)} of them on the core image and the others on stand-in images," if core else "on stand-in images"
                self.assertRegex(line, rf"^  exit criterion {criterion}: \d+ of \d+ checks hold, {on} signed with a throwaway key, in a virtual machine {where}$")
        self.assertEqual([check.id for check in checks.CHECKS if suite.on_the_core_image(check)], ["c1-core-boot-generic"])
        # A check that reads one stand-in beside the core image is not on the core image.
        mixed = judge.Check("c1-x", 1, "a check", lambda runs: [], (("boot", "core-generic"), ("baseline", "setup-generic")),
                            (judge.Control((("boot", "reset"),), "reset", "a reset"),))
        self.assertFalse(suite.on_the_core_image(mixed))
        # It is said after the verdicts of every run, and main has one way out after them.
        source = (HOME / "tm" / "suite.py").read_text()
        self.assertEqual(source.count("for line in shows(outcomes, kvm):"), 1)

    def test_checks_and_scenarios_name_each_other(self):
        scenarios = {scenario.name: scenario for scenario in SCENARIOS}
        self.assertEqual(len(scenarios), len(SCENARIOS))
        used = set()
        for check in checks.CHECKS:
            for _, name in check.uses + tuple(pair for control in check.controls for pair in control.swap):
                self.assertIn(name, scenarios, check.id)
                used.add(name)
        # A scenario no check reads is a boot that can go wrong unseen.
        self.assertEqual(sorted(set(scenarios) - used), [])
        for scenario in SCENARIOS:
            if scenario.after:
                self.assertEqual(scenarios[scenario.after].after, "", scenario.name)
                self.assertIn(scenario.tpm, ("kept", "new"))
            self.assertRegex(scenario.word, r"^[a-z]{0,16}$")
            # The power button is pressed for the core image and for nothing else: a stand-in is
            # told its scenario and powers itself off.
            self.assertEqual(scenario.button, CORE_SAID_ALL if scenario.disk.startswith("core:") else "", scenario.name)
            self.assertRegex(scenario.disk, r"^(core:generic|standin:(pcr7|default)|[a-z-]+)$")

    def test_the_core_image_gets_a_larger_disk_one_press_and_the_hosts_own_reading(self):
        # The suite's own step that hands a scenario to the machine, with the tools it starts
        # replaced: how large the disk is, what the boot is given, and what the judge will read.
        built = {"usrhash": "ab" * 32, "id": "an-image", "version": "1.2.3", "variant": "generic"}
        read = {"/EFI/Linux/one.efi": "usrhash=" + "ab" * 32 + " rw"}
        by_name = {scenario.name: scenario for scenario in SCENARIOS}
        with tempfile.TemporaryDirectory() as folder:
            work = Work(pathlib.Path(folder))
            for part in (work.core, work.small, work.stores, work.runs):
                part.mkdir()
            (work.core / "generic.raw").write_bytes(b"the image as it was built")
            (work.core / "generic.json").write_text(json.dumps(built))
            (work.small / "generic-own.raw").write_bytes(b"a small image")
            for store in ("own", "setup"):
                (work.stores / f"{store}.fd").write_bytes(store.encode())
            asked = []
            with mock.patch.object(suite, "copy", shutil.copyfile), mock.patch.object(suite, "signers", lambda work, disk: {}), \
                 mock.patch.object(suite, "command_lines", lambda disk: asked.append(disk) or read), \
                 mock.patch.object(suite.machine, "new_tpm", lambda tpm: None):
                for name, store in (("core-generic", "own"), ("setup-core-generic", "setup")):
                    run = work.runs / name
                    run.mkdir()
                    boot, given = suite.prepare(work, by_name[name], run)
                    # The image ends where the build ended it. A node's disk is larger, and the
                    # first boot makes the node's own partition in the room behind the image.
                    self.assertEqual(suite.CORE_DISK, 12 * 1024 ** 3)
                    self.assertEqual(boot.disks, (run / "disk.raw",))
                    self.assertEqual(boot.disks[0].stat().st_size, suite.CORE_DISK)
                    with open(boot.disks[0], "rb") as disk:
                        self.assertEqual(disk.read(26), b"the image as it was built\0")
                    self.assertEqual(boot.keystore.read_bytes(), store.encode())
                    # One press, when the image has said everything, and nothing told to the image.
                    self.assertEqual((boot.button, boot.limit, boot.may_reset), (CORE_SAID_ALL, 900, False))
                    self.assertEqual((given["word"], given["witness"], given["from"]), ("", False, ""))
                    # The judge reads what the build said it made, and what the host itself read
                    # from the kernel image on this scenario's own disk.
                    self.assertEqual((given["built"], given["command_lines"]), (built, read))
                    self.assertEqual(asked[-1], run / "disk.raw")
                # A stand-in keeps its size, is not pressed, and carries neither statement.
                run = work.runs / "own-generic"
                run.mkdir()
                boot, given = suite.prepare(work, by_name["own-generic"], run)
                self.assertEqual((boot.disks[0].read_bytes(), boot.button), (b"a small image", ""))
                self.assertEqual(sorted(given), ["disk", "files", "from", "store", "tpm", "witness", "word"])
                self.assertEqual(len(asked), 2)

    def test_the_check_ids_are_the_ones_others_store(self):
        self.assertEqual([check.id for check in checks.CHECKS], [
            "c1-boot-generic", "c1-boot-realtime", "c1-refuse-other-key", "c1-refuse-unsigned", "c1-refuse-altered",
            "c1-refuse-kernel-image", "c1-core-boot-generic", "c2-modules-generic", "c2-modules-realtime", "c3-update-stays",
            "c3-revert-by-boot-counting", "c3-revert-by-agent", "c4-disk-bound", "c4-unlock-after-update",
            "c4-locked-after-rotation"])
        for check in checks.CHECKS:
            self.assertEqual(check.id[:2], f"c{check.criterion}")
        self.assertEqual({check.criterion for check in checks.CHECKS}, {1, 2, 3, 4})
        # Each check keeps its controls: one taken away would leave the check passing as before.
        self.assertEqual([[control.must_report for control in check.controls] for check in checks.CHECKS], [
            ["setup-mode", "reset", "platform-ring"], ["setup-mode", "wrong-kernel"], ["candidate-ran", "no-refusal"],
            ["candidate-ran", "not-as-stated"], ["candidate-ran", "not-as-stated"], ["candidate-ran", "no-refusal"],
            ["setup-mode", "no-report"], ["unsigned-module-loaded"], ["unsigned-module-loaded"],
            ["not-marked-good", "reverted-by-agent"], ["no-crash", "marked-good"], ["no-revert", "not-marked-good"],
            ["not-bound"], ["data-locked"], ["unlocked-after-rotation"]])

    def test_an_image_is_told_its_scenario_on_its_own_boot_partition(self):
        # Nothing reaches an image through the firmware's tables or a credential: the bench has no such channel.
        for path in ours():
            if path.relative_to(HOME).parts[0] in ("small", "standin"):
                text = path.read_text(errors="replace").lower()
                for channel in ("smbios", "dmidecode", "/sys/class/dmi", "fw_cfg", "systemd-creds", "credentials.directory"):
                    self.assertNotIn(channel, text, path.name)
        library = (HOME / "standin/mkosi.extra/usr/local/lib/standin/lib.sh").read_text()
        self.assertIn('"$(esp)/standin/scenario"', library)

    def test_the_stand_ins_units_are_enabled_by_links(self):
        wants = HOME / "standin/mkosi.extra/etc/systemd/system/multi-user.target.wants"
        self.assertEqual(sorted(path.name for path in wants.iterdir()), [f"{unit}.service" for unit in UNITS])
        for unit in UNITS:
            # systemd reads a link here and nothing else: a copy of the unit file enables nothing.
            self.assertTrue((wants / f"{unit}.service").is_symlink(), unit)
            self.assertEqual(os.readlink(wants / f"{unit}.service"), f"../{unit}.service")
        self.assertIn("symlinks=True", (HOME / "tm" / "build.py").read_text())
