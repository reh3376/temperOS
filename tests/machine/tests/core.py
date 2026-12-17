"""The core image's definition, `os/core/` of the repository, held by reading it and by running
the one script of it that runs at build time: who signs, where Ubuntu's names and temperOS's own
name are, what the image's report may do, and what the build is told.
"""

import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

from tm import build, names
from tm.scenarios import CORE_SAID_ALL

from .laws import SIGNING

CORE = names.core()
UBUNTU = pathlib.PurePath("mkosi.conf.d/ubuntu")
RELEASE = pathlib.PurePath("mkosi.extra/usr/lib/os-release")
REPORT = CORE / "mkosi.extra/usr/lib/boot-report/report"
MOUNT = pathlib.PurePath("mkosi.initrd.conf/mkosi.extra/usr/lib/systemd/system/sysroot-etc.mount")


def definition():
    """Every file of the definition that a build is handed, by its path inside it: not its
    documents, and not what the build stage leaves out of its copy."""
    found = {}
    for path in sorted(CORE.rglob("*")):
        inside = path.relative_to(CORE)
        if inside.parts[0] in build.LEFT_BY_HAND or path.name in build.LEFT_ANYWHERE:
            continue
        if path.is_file() and not path.is_symlink() and path.suffix != ".md":
            found[inside] = path.read_text()
    return found


def finalized(profiles="generic", image="temperos", version="0.0.1"):
    """Runs the definition's finalize script as mkosi does, on a copy of the files the definition
    adds to an image. Returns how it ended and the folder's files, each with its text."""
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder) / "root"
        shutil.copytree(CORE / "mkosi.extra", root, symlinks=True)
        done = subprocess.run([shutil.which("sh"), str(CORE / "mkosi.finalize")], capture_output=True, text=True, timeout=60,
                              env={"BUILDROOT": str(root), "SRCDIR": str(CORE), "PROFILES": profiles, "IMAGE_ID": image,
                                   "IMAGE_VERSION": version, "PATH": os.environ.get("PATH", "/usr/bin:/bin")})
        return done, {path.relative_to(root).as_posix(): path.read_text() for path in sorted(root.rglob("*")) if path.is_file()}


class Core(unittest.TestCase):
    def test_mkosi_signs_nothing_of_the_core_image(self):
        files = definition()
        self.assertGreaterEqual(len(files), 18)
        for inside, text in files.items():
            for tool in SIGNING:
                self.assertIsNone(re.search(tool, text), f"{inside} names {tool}")
        # It builds unsigned boot files, and whoever holds the key signs them.
        main = files[pathlib.PurePath("mkosi.conf")]
        for line in ("SecureBoot=no", "SignExpectedPcr=no", "UnifiedKernelImages=unsigned", "Verity=hash", "MinimumVersion=27.1"):
            self.assertIn(f"\n{line}\n", main)
        # What the image takes from a command line is one line of the definition, and it is signed
        # with the kernel image. The hash of /usr is the only word mkosi adds.
        self.assertEqual(re.findall(r"^KernelCommandLine.*$", "\n".join(files.values()), re.M),
                         ["KernelCommandLine=console=ttyS0 rw loglevel=4 systemd.firstboot=off systemd.show_status=error systemd.getty_auto=no"])
        # The build stage signs with the signing module, after mkosi is done.
        source = (names.HOME / "tm" / "build.py").read_text()
        self.assertIn("        sign_boot_partition(disk, *own, scratch)\n", source[source.index("def core(work):"):])

    def test_ubuntus_names_are_in_one_folder_of_the_definition(self):
        files = definition()
        own = {inside for inside in files if inside.is_relative_to(UBUNTU)}
        self.assertEqual(sorted(str(inside.relative_to(UBUNTU)) for inside in own),
                         ["mkosi.conf", "mkosi.conf.d/generic.conf", "mkosi.conf.d/rt.conf"])
        for inside, text in files.items():
            if inside in own:
                continue
            for word in ("resolute", "snapshot.ubuntu.com", "archive.ubuntu.com", "linux-image", "Distribution=", "Release=", "Packages="):
                self.assertNotIn(word, text, f"{inside} names {word}")
        # The archive itself is not named in the definition at all: the build writes the snapshot's sources.
        for inside, text in files.items():
            self.assertNotIn("://", text, str(inside))
        self.assertFalse((CORE / "mkosi.sandbox/etc/apt/sources.list.d").exists())
        source = (names.HOME / "tm" / "build.py").read_text()
        self.assertEqual(len(re.findall(r"^ +snapshot_sources\(definition, snapshot\)$", source, re.M)), 2)
        # Each kernel variant is a profile that adds one package, named with its version.
        for profile, kernel in (("generic", "generic"), ("rt", "realtime")):
            text = files[UBUNTU / "mkosi.conf.d" / f"{profile}.conf"]
            self.assertIn(f"\n[Match]\nProfiles={profile}\n", text)
            self.assertRegex(text, rf"\nPackages=linux-image-[0-9][0-9.]*-[0-9]+-{kernel}\n$")

    def test_the_images_name_is_in_one_file(self):
        files = definition()
        for inside, text in files.items():
            if inside != RELEASE:
                self.assertNotIn("temperos", text.lower(), str(inside))
        release = names.assignments(CORE / RELEASE)
        self.assertEqual(sorted(release), ["ID", "NAME", "PRETTY_NAME", "SYSEXT_LEVEL", "VERSION_ID"])
        self.assertEqual((release["ID"], release["NAME"]), ("temperos", "temperOS"))
        self.assertRegex(release["VERSION_ID"], r"^[0-9]+\.[0-9]+\.[0-9]+$")
        # The build reads the name and the version there and tells mkosi, and the files' times are
        # the snapshot's date, whatever the day of the build.
        command = build.core_command(release, "generic", "20261212T000000Z", pathlib.Path("/w/packages"))
        self.assertEqual(command[0], names.mkosi())
        self.assertEqual(command[1:], ["--force", "--profile=generic", "--image-id=temperos", f"--image-version={release['VERSION_ID']}",
                                       "--source-date-epoch=1797033600", "--package-cache-directory=/w/packages",
                                       "--incremental=yes", "--cache-directory=cache", "build"])
        self.assertEqual(build.core_command(release, "rt", "20270101T120000Z", pathlib.Path("/p"))[2:6],
                         ["--profile=rt", "--image-id=temperos", f"--image-version={release['VERSION_ID']}", "--source-date-epoch=1798804800"])

    def test_the_finalize_script_writes_the_variant_the_first_boots_partitions_and_the_base_of_etc(self):
        done, files = finalized()
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(files["usr/lib/os-release"], (CORE / RELEASE).read_text() + "VARIANT_ID=generic\n")
        # The first boot is given every partition the build made, by type and size, and the root
        # partition, which the build does not make.
        made = sorted(path.name for path in (CORE / "mkosi.repart").iterdir())
        self.assertEqual(made, ["00-esp.conf", "10-usr-a-verity.conf", "11-usr-a.conf", "20-usr-b-verity.conf", "21-usr-b.conf"])
        self.assertEqual(sorted(name.removeprefix("usr/lib/repart.d/") for name in files if name.startswith("usr/lib/repart.d/")),
                         made + ["50-root.conf"])
        for name in made:
            at_build, at_boot = (CORE / "mkosi.repart" / name).read_text(), files[f"usr/lib/repart.d/{name}"]
            self.assertRegex(at_boot, r"^\[Partition\]\nType=[a-z-]+\nSizeMinBytes=[0-9]+[MG]\nSizeMaxBytes=[0-9]+[MG]\n$", name)
            self.assertEqual([line for line in at_build.split("\n") if line in at_boot.split("\n")], at_boot.split("\n"), name)
        # Slot B is as large as slot A, and empty.
        for kind in ("verity", ""):
            a, b = (files[f"usr/lib/repart.d/{number}-usr-{slot}{'-' + kind if kind else ''}.conf"] for number, slot in
                    ((10 if kind else 11, "a"), (20 if kind else 21, "b")))
            self.assertEqual(a, b)
        for name in ("20-usr-b-verity.conf", "21-usr-b.conf"):
            self.assertIn("\nLabel=_empty\n", (CORE / "mkosi.repart" / name).read_text())
        # The boot partition is given what the boot loader reads, and /usr is the one other
        # partition the build fills.
        copied = {name: re.findall(r"^CopyFiles=(.*)$", (CORE / "mkosi.repart" / name).read_text(), re.M) for name in made}
        self.assertEqual(copied, {"00-esp.conf": ["/boot:/", "/efi:/"], "10-usr-a-verity.conf": [], "11-usr-a.conf": ["/usr:/"],
                                  "20-usr-b-verity.conf": [], "21-usr-b.conf": []})
        # /boot holds the unified kernel image. What Ubuntu's kernel package leaves beside it is
        # taken out by the build, so the one kernel on the boot partition is the signed one.
        ubuntu = (CORE / UBUNTU / "mkosi.conf").read_text()
        self.assertEqual(re.findall(r"^(?:RemoveFiles=| +)(/\S+)$", ubuntu, re.M),
                         ["/boot/vmlinuz-*", "/boot/System.map-*", "/boot/config-*"])
        # The built /etc becomes the base of the node's /etc, inside /usr.
        self.assertEqual({name.removeprefix("usr/share/factory/") for name in files if name.startswith("usr/share/factory/etc/")},
                         {name for name in files if name.startswith("etc/")})
        self.assertGreaterEqual(len([name for name in files if name.startswith("etc/")]), 1)
        self.assertEqual(finalized("rt")[1]["usr/lib/os-release"].splitlines()[-1], "VARIANT_ID=rt")

    def test_a_build_with_no_variant_two_or_another_name_stops(self):
        for given in ({"profiles": ""}, {"profiles": "generic,rt"}, {"profiles": "virtual"}, {"image": "standin"}, {"image": ""},
                      {"version": "0.0.2"}, {"version": ""}):
            done, files = finalized(**given)
            self.assertEqual(done.returncode, 1, given)
            self.assertRegex(done.stderr, r"^the build (is given one profile, generic or rt,|was given the image id) ", given)
            self.assertNotIn("usr/share/factory/etc/issue", files, given)

    def test_the_report_says_what_it_sees_and_writes_nothing(self):
        text = REPORT.read_text()
        self.assertTrue(os.access(REPORT, os.X_OK) and os.access(CORE / "mkosi.finalize", os.X_OK))
        self.assertEqual(subprocess.run([shutil.which("sh"), "-n", str(REPORT)], capture_output=True, text=True, timeout=60).returncode, 0)
        # Its one output is the fact lines, and what the host waits for is the last of a boot.
        self.assertIn('say() { echo "REPORT v=1 role=core $*"; }', text)
        said = re.findall(r'^\s*(?:say|\*\w+\.target\*\) say|\*\) say) "(phase=[a-z]+)', text, re.M) + re.findall(r'say "(phase=end end=[a-z]+)"', text)
        self.assertEqual([word for word in said if not word.startswith("phase=end")], ["phase=facts", "phase=keys"])
        self.assertEqual(sorted(set(word for word in said if word.startswith("phase=end"))),
                         ["phase=end end=other", "phase=end end=poweroff", "phase=end end=reboot"])
        self.assertEqual(CORE_SAID_ALL, "role=core phase=keys")
        # It writes no file and starts nothing that changes the machine. The only redirection is
        # of a tool's complaints, to nowhere.
        self.assertNotIn(">", text.replace("2>/dev/null", ""))
        for word in ("mkdir", "rm ", "tee", "touch", "mount ", "systemctl start", "systemctl stop", "systemctl enable", "modprobe", "insmod"):
            self.assertNotIn(word, text, word)
        # Nothing reaches the image through the firmware's tables or a credential.
        for inside, held in definition().items():
            for channel in ("smbios", "dmidecode", "/sys/class/dmi", "fw_cfg", "systemd-creds", "credentials.directory"):
                self.assertNotIn(channel, held.lower(), f"{inside} names {channel}")

    def test_what_runs_is_named_and_etc_is_put_together_before_the_system_starts(self):
        preset = (CORE / "mkosi.extra/usr/lib/systemd/system-preset/00-core.preset").read_text()
        self.assertEqual([line for line in preset.split("\n") if line and not line.startswith("#")], ["enable boot-report.service", "disable *"])
        unit = (CORE / "mkosi.extra/usr/lib/systemd/system/boot-report.service").read_text()
        for line in ("ExecStart=/usr/lib/boot-report/report boot", "ExecStop=/usr/lib/boot-report/report end", "StandardOutput=journal+console"):
            self.assertIn(f"\n{line}\n", unit)
        # The mount is required by the initrd's last target through a link: systemd reads a link there.
        link = CORE / MOUNT.parent / "initrd-fs.target.requires" / MOUNT.name
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), f"../{MOUNT.name}")
        mount = (CORE / MOUNT).read_text()
        self.assertIn("\nOptions=lowerdir=/sysroot/usr/share/factory/etc,upperdir=/sysroot/etc,workdir=/sysroot/.etc-work,"
                      "redirect_dir=off,index=off,metacopy=off\n", mount)
        self.assertIn("\nBefore=initrd-fs.target initrd-parse-etc.service\n", mount)
        root = (CORE / "mkosi.extra/usr/lib/repart.d/50-root.conf").read_text()
        self.assertIn("\nMakeDirectories=/etc /.etc-work\n", root)
        # The definition is copied with its links, as the stand-in's is.
        self.assertEqual((names.HOME / "tm" / "build.py").read_text().count("symlinks=True"), 2)

    def test_what_a_build_by_hand_leaves_is_not_the_definition(self):
        # The folders a build in place leaves, a developer's own settings for mkosi, which mkosi
        # reads when it finds them, and a file manager's notes. The workshop is not given them,
        # and the build stage does not hand them to mkosi wherever it is run.
        kept_out = [line for line in (CORE / ".dockerignore").read_text().split("\n") if line and not line.startswith("#")]
        self.assertEqual(kept_out, [*build.LEFT_BY_HAND, *(f"**/{name}" for name in build.LEFT_ANYWHERE)])
        self.assertEqual((build.LEFT_BY_HAND, build.LEFT_ANYWHERE), (("out", "pkgcache", "cache", "mkosi.local", "mkosi.local.conf"), (".DS_Store",)))
        # The three folders are the ones the definition and the build's own command name.
        main = (CORE / "mkosi.conf").read_text()
        self.assertIn("\nOutputDirectory=out\n", main)
        self.assertIn("\nPackageCacheDirectory=pkgcache\n", main)
        self.assertIn("--cache-directory=cache", build.core_command({"ID": "a", "VERSION_ID": "1"}, "generic", "20261212T000000Z", "/p"))
        with tempfile.TemporaryDirectory() as folder:
            source, copy = pathlib.Path(folder) / "core", pathlib.Path(folder) / "copy"
            shutil.copytree(CORE, source, symlinks=True, ignore=build.not_the_definition(CORE))
            before = sorted(path.relative_to(source).as_posix() for path in source.rglob("*"))
            self.assertIn("mkosi.conf", before)
            self.assertIn(".dockerignore", before)
            for left in ("out/temperos_0.0.1.raw", "pkgcache/archives/a.deb", "cache/x", "mkosi.local/a.conf"):
                (source / left).parent.mkdir(parents=True)
                (source / left).write_text("left")
            for left in ("mkosi.local.conf", ".DS_Store", "mkosi.extra/usr/lib/.DS_Store"):
                (source / left).write_text("left")
            # A folder of one of those names deeper in the definition is the image's own.
            (source / "mkosi.extra/usr/lib/out").mkdir()
            (source / "mkosi.extra/usr/lib/out/kept").write_text("kept")
            shutil.copytree(source, copy, symlinks=True, ignore=build.not_the_definition(source))
            after = sorted(path.relative_to(copy).as_posix() for path in copy.rglob("*"))
            self.assertEqual(after, sorted(before + ["mkosi.extra/usr/lib/out", "mkosi.extra/usr/lib/out/kept"]))
            self.assertTrue((copy / MOUNT.parent / "initrd-fs.target.requires" / MOUNT.name).is_symlink())
        # The build stage copies the definition this way and no other.
        source = (names.HOME / "tm" / "build.py").read_text()
        self.assertIn("        shutil.copytree(names.core(), definition, symlinks=True, ignore=not_the_definition(names.core()))\n",
                      source[source.index("def core(work):"):])
