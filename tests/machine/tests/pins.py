"""The pins: every input from outside is named by date or digest and checked after use."""

import datetime
import os
import re
import shutil
import subprocess
import unittest

from tm import names, pins

SNAPSHOT = "20261212T000000Z"
URL = "https://snapshot.ubuntu.com/ubuntu/20261212T000000Z"
LISTS = [f"snapshot.ubuntu.com_ubuntu_{SNAPSHOT}_dists_{suite}_InRelease" for suite in ("resolute", "resolute-updates", "resolute-security")]
POLICY = f"""systemd:
  Installed: 259.9-0ubuntu0.1
  Candidate: 259.9-0ubuntu0.1
  Version table:
 *** 259.9-0ubuntu0.1 500 (phased 80%)
        500 {URL} resolute-updates/main amd64 Packages
        100 /var/lib/dpkg/status
     259.5-0ubuntu1 500
        500 {URL} resolute/main amd64 Packages
openssl:
  Installed: 3.5.5-1ubuntu3.9
  Candidate: 3.5.5-1ubuntu3.8
  Version table:
 *** 3.5.5-1ubuntu3.9 100
        100 /var/lib/dpkg/status
     3.5.5-1ubuntu3.8 500
        500 {URL} resolute-security/main amd64 Packages
"""
FETCHED = f"""Get:1 {URL} resolute InRelease [136 kB]
Get:2 {URL} resolute-updates InRelease [137 kB]
Hit:3 {URL} resolute-security InRelease
"""


class Pins(unittest.TestCase):
    def test_the_pin_file_names_the_base_image_by_digest_and_one_snapshot_date(self):
        self.assertEqual(sorted(names.PINS), ["image", "snapshot"])
        self.assertRegex(names.PINS["image"], r"^ubuntu:26\.04@sha256:[0-9a-f]{64}$")
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        self.assertEqual(pins.snapshot_problems(names.PINS["snapshot"], now), [])
        self.assertEqual(names.archive_url(SNAPSHOT), URL + "/")

    def test_a_snapshot_date_is_written_one_way_and_lies_in_the_past(self):
        now = datetime.datetime(2026, 12, 13, 12, 0, 0)
        self.assertEqual(pins.snapshot_problems(SNAPSHOT, now), [])
        # The service serves a date in the future as today, with no error.
        for date in ("20261214T000000Z", "20261213T120000Z", "20270101T000000Z"):
            self.assertEqual(len(pins.snapshot_problems(date, now)), 1, date)
        for date in ("", "latest", "2026-12-12", "20261212", "20261212T000000", "20261212t000000z", "20261212T000000Z ",
                     "20261212T000000Z/../x", "20261340T000000Z", "20261212T250000Z"):
            self.assertEqual(len(pins.snapshot_problems(date, now)), 1, date)

    def test_every_index_apt_holds_is_the_snapshots(self):
        self.assertEqual(pins.lists_problems(LISTS + ["lock", "partial", "auxfiles"], SNAPSHOT), [])
        live = "archive.ubuntu.com_ubuntu_dists_resolute_InRelease"
        other = "snapshot.ubuntu.com_ubuntu_20261101T000000Z_dists_resolute_InRelease"
        for name in (live, other, "ppa.launchpadcontent.net_x_ubuntu_dists_resolute_InRelease"):
            self.assertEqual(len(pins.lists_problems(LISTS + [name], SNAPSHOT)), 1, name)
        for missing in LISTS:
            self.assertEqual(len(pins.lists_problems([name for name in LISTS if name != missing], SNAPSHOT)), 1, missing)
        self.assertEqual(len(pins.lists_problems([], SNAPSHOT)), 3)

    def test_apts_own_account_of_a_package_is_read(self):
        (systemd, openssl) = pins.read_policy(POLICY)
        self.assertEqual(systemd[:2], ("259.9-0ubuntu0.1", "259.9-0ubuntu0.1"))
        self.assertEqual(systemd[2], {"259.9-0ubuntu0.1": [f"{URL} resolute-updates/main amd64 Packages", "/var/lib/dpkg/status"],
                                      "259.5-0ubuntu1": [f"{URL} resolute/main amd64 Packages"]})
        self.assertEqual(openssl[:2], ("3.5.5-1ubuntu3.9", "3.5.5-1ubuntu3.8"))

    def test_a_package_is_the_snapshots_candidate_and_offered_by_it(self):
        (systemd, openssl) = pins.read_policy(POLICY)
        self.assertEqual(pins.version_problems("systemd", systemd[0], systemd[1], systemd[2], SNAPSHOT), [])
        # Installed from the live archive before the sources were replaced: newer than the snapshot's.
        found = pins.version_problems("openssl", openssl[0], openssl[1], openssl[2], SNAPSHOT)
        self.assertEqual(len(found), 2)
        self.assertRegex(found[0], "the snapshot's is 3.5.5-1ubuntu3.8")
        self.assertRegex(found[1], "not offered by the snapshot")
        elsewhere = {"1.0": [f"{URL} resolute/main amd64 Packages", "http://archive.ubuntu.com/ubuntu resolute/main amd64 Packages"]}
        self.assertEqual(len(pins.version_problems("x", "1.0", "1.0", elsewhere, SNAPSHOT)), 1)
        # An older snapshot's address begins differently, and is somewhere else too.
        older = {"1.0": ["https://snapshot.ubuntu.com/ubuntu/20261101T000000Z resolute/main amd64 Packages"]}
        self.assertEqual(len(pins.version_problems("x", "1.0", "1.0", older, SNAPSHOT)), 2)

    def test_what_mkosis_apt_fetched_is_read_from_its_output(self):
        self.assertEqual(pins.fetch_problems(FETCHED, SNAPSHOT), [])
        self.assertEqual(len(pins.fetch_problems("", SNAPSHOT)), 1)
        self.assertEqual(len(pins.fetch_problems(FETCHED + "Get:4 http://archive.ubuntu.com/ubuntu resolute InRelease\n", SNAPSHOT)), 1)
        # mkosi's apt-get update ends with success after these.
        for failure in (f"Err:4 {URL} resolute-updates InRelease\n", "W: Failed to fetch https://snapshot.ubuntu.com/x  404\n",
                        "E: Some index files failed to download. They have been ignored, or old ones used instead.\n"):
            self.assertGreaterEqual(len(pins.fetch_problems(FETCHED + failure, SNAPSHOT)), 1, failure)

    def test_the_guests_kernel_packages_are_found_on_either_architecture(self):
        # On an arm64 machine x86-64 is a foreign architecture and apt writes ":amd64" after each
        # name. On an x86-64 machine, such as CI's, it writes the bare name.
        setup = (names.HOME / "workshop" / "setup.sh").read_text()
        function = re.findall(r"^kernel_packages\(\) \{.*\}$", setup, re.M)
        self.assertEqual(len(function), 1)
        for suffix in (":amd64", ""):
            answer = "".join(f"{line}{suffix}\n" for line in (
                "linux-image-generic", "  Depends: linux-image-7.0.0-48-generic", "  Depends: linux-modules-7.0.0-48-generic",
                "  Depends: linux-main-modules-zfs-7.0.0-48-generic"))
            script = f'apt-cache() {{ printf "%s" "$ANSWER"; }}\n{function[0]}\nkernel_packages linux-image-generic\n'
            done = subprocess.run([shutil.which("bash"), "-c", script], capture_output=True, text=True, timeout=60,
                                  env={"ANSWER": answer, "PATH": os.environ.get("PATH", "/usr/bin:/bin")})
            self.assertEqual((done.returncode, done.stderr), (0, ""), suffix)
            self.assertEqual(done.stdout.split(), ["linux-image-7.0.0-48-generic", "linux-modules-7.0.0-48-generic"], suffix)

    def test_the_set_up_says_how_long_each_of_its_steps_took(self):
        # The first run on CI spent 20 of its 28 minutes in the set-up, and its log did not say where.
        setup = (names.HOME / "workshop" / "setup.sh").read_text()
        function = re.findall(r"^took\(\) \{.*\}$", setup, re.M)
        self.assertEqual(len(function), 1)
        script = f'since=4; SECONDS=7\n{function[0]}\ntook "one step"; SECONDS=19; took "the next"\n'
        done = subprocess.run([shutil.which("bash"), "-c", script], capture_output=True, text=True, timeout=60,
                              env={"PATH": os.environ.get("PATH", "/usr/bin:/bin")})
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(done.stdout, "  one step: 3 s\n  the next: 12 s\n")
        # Each numbered step of the script, and each command that fetches, is followed by its time.
        steps = re.split(r"^# [1-5]\. ", setup, flags=re.M)
        self.assertEqual(len(steps), 6)
        for number, step in enumerate(steps[1:], 1):
            self.assertIn('took "', step, f"step {number}")
            last_fetch = max(step.rfind("apt-get update"), step.rfind("apt-get install"), step.rfind("apt-get dist-upgrade"),
                             step.rfind("apt-get $snapshot_first install"), step.rfind("apt-get download"))
            self.assertGreater(step.rfind('took "'), last_fetch, f"step {number}")

    def test_what_came_from_the_live_archive_is_put_at_the_snapshots_version_up_or_down(self):
        # apt goes down to an older version only for a source with a priority above 1000. The two
        # commands of that step are given it, and apt's own settings are left as they were.
        setup = (names.HOME / "workshop" / "setup.sh").read_text()
        self.assertEqual(setup.count("Pin-Priority: 1001"), 1)
        self.assertEqual(setup.count('snapshot_first="-o Dir::Etc::Preferences=/opt/workshop/snapshot-first.pref"'), 1)
        given = [line.strip() for line in setup.split("\n") if "$snapshot_first" in line]
        self.assertEqual(len(given), 2)
        self.assertTrue(given[0].startswith('v=$(apt-cache $snapshot_first policy "$p" '), given[0])
        self.assertEqual(given[1], 'quiet pin-live apt-get $snapshot_first install -y --allow-downgrades "${want[@]}"')
        self.assertNotIn("/etc/apt/preferences", setup)

    def test_ubuntus_names_are_in_one_file(self):
        # A name of Ubuntu's in the code would have to change with the release. They are in ubuntu.conf.
        words = {"resolute", "snapshot.ubuntu.com", "linux-image", "OVMF", "archive.ubuntu.com", "ubuntu:2"}
        for path in sorted((names.HOME / "tm").glob("*.py")) + [names.HOME / "stage.py", names.HOME / "run", names.HOME / "small" / "init",
                                                               names.HOME / "standin" / "mkosi.conf", names.HOME / "workshop" / "setup.sh",
                                                               names.HOME / "workshop" / "Dockerfile"]:
            text = path.read_text()
            for word in words:
                self.assertIsNone(re.search(re.escape(word), text), f"{path.name} names {word}")
        self.assertGreaterEqual(len(names.UBUNTU), 15)
