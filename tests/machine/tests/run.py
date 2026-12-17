"""The script that starts everything, `run`: what each of its containers is given, and where it
agrees to leave a run's records.
"""

import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from tm import names

RUN = names.HOME / "run"


def commands():
    """The script's commands, each on one line."""
    return [line.strip() for line in RUN.read_text().replace("\\\n", " ").split("\n")]


def containers():
    """The script's three `docker run` commands: the build stage, the boot stage, the copy of the records."""
    found = [re.sub(r"\s+", " ", line) for line in commands() if line.startswith("docker run ")]
    return {("build" if "stage.py build" in line else "boot" if "stage.py boot" in line else "out"): line for line in found}, len(found)


def run(*arguments, cwd):
    """Starts the script where no docker can be found, so that it stops there at the latest."""
    with tempfile.TemporaryDirectory() as tools:
        for tool in ("dirname", "mkdir"):
            os.symlink(shutil.which(tool), pathlib.Path(tools) / tool)
        return subprocess.run([shutil.which("bash"), str(RUN), *arguments], cwd=cwd, env={"PATH": tools},
                              capture_output=True, text=True, timeout=60)


DOCKER = """#!/bin/bash
# In place of docker: it writes down what it is asked, and fails where it is told to.
echo "$*" >> "$TOLD"
case "$*" in
  *"stage.py build"*) exit "${BUILD:-0}" ;;
  *"stage.py boot"*) exit "${BOOT:-0}" ;;
  "build "*) exit "${WORKSHOP:-0}" ;;
esac
exit 0
"""


def staged(core=True, pin=None, **fails):
    """Runs a copy of the script with a docker that does nothing, and that fails at the stages named.
    Returns how the script ended and what docker was asked, in order. Without `core` the copy's
    repository holds no definition of the core image. With `pin` the copy's pin file is changed."""
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        home, tools, workflows = folder / "repo/tests/machine", folder / "tools", folder / "repo/.github/workflows"
        for path in (home, tools, workflows):
            path.mkdir(parents=True)
        (workflows / "ci.yml").write_text("name: ci\n")
        if core:
            (folder / "repo/os/core").mkdir(parents=True)
            (folder / "repo/os/core/mkosi.conf").write_text("[Output]\nFormat=disk\n")
        for name in ("run", "workshop.pin"):
            shutil.copyfile(names.HOME / name, home / name)
        if pin:
            (home / "workshop.pin").write_text(pin((home / "workshop.pin").read_text()))
        for tool in ("dirname", "mkdir", "sed", "date"):
            os.symlink(shutil.which(tool), tools / tool)
        (tools / "docker").write_text(DOCKER)
        (tools / "docker").chmod(0o755)
        told = folder / "told"
        done = subprocess.run([shutil.which("bash"), str(home / "run")], cwd=folder, capture_output=True, text=True, timeout=60,
                              env={"PATH": str(tools), "TOLD": str(told), **{name.upper(): str(code) for name, code in fails.items()}})
        return done, told.read_text().splitlines() if told.exists() else []


class Run(unittest.TestCase):
    def test_the_boot_stage_has_no_privilege_no_network_and_one_device(self):
        (stages, count) = containers()
        self.assertEqual((sorted(stages), count), (["boot", "build", "out"], 3))
        boot = stages["boot"]
        for flag in ("--network none", "--cap-drop ALL", "--security-opt no-new-privileges", "--rm"):
            self.assertIn(f" {flag} ", boot)
        for flag in ("--cap-add", "--privileged", "unconfined", "--device", "--pid", "--ipc", "--userns", "--env", " -e ", "--mount", "docker.sock"):
            self.assertNotIn(flag, boot)
        # Hardware virtualisation is the one device, and only where the host has it.
        self.assertIn(" $kvm ", boot)
        self.assertEqual([line for line in commands() if "--device" in line], ['if [ -e /dev/kvm ]; then kvm="--device /dev/kvm"; fi'])
        self.assertTrue(boot.endswith('python3 -I stage.py boot /work $require_kvm < "$workflow" || status=$?'))

    def test_the_build_stage_alone_may_mount_and_reach_the_network(self):
        (stages, _) = containers()
        build = stages["build"]
        self.assertIn(" --cap-add SYS_ADMIN ", build)
        for flag in ("--privileged", "--device", "--pid", "--ipc", "--userns", "--env", " -e ", "--mount", "docker.sock", "--network"):
            self.assertNotIn(flag, build)
        self.assertTrue(build.endswith("python3 -I stage.py build /work || status=$?"))
        self.assertIn(" --network none --cap-drop ALL --security-opt no-new-privileges ", stages["out"])

    def test_no_container_is_given_a_folder_of_the_host(self):
        (stages, _) = containers()
        given = {name: re.findall(r"(?:--volume|-v) (\S+)", line) for name, line in stages.items()}
        self.assertEqual(given, {"build": ['"$volume:/work"'], "boot": ['"$volume:/work"'], "out": ['"$volume:/work:ro"']})
        text = RUN.read_text()
        self.assertEqual(len(re.findall(r"volume=temperos-test-machine-\$id\n", text)), 1)

    def test_nothing_of_a_run_is_kept(self):
        text = RUN.read_text()
        self.assertIn("\nset -euo pipefail\n", text)
        self.assertIn("docker build --no-cache ", " ".join(commands()))
        for line in ('docker volume rm -f "$volume" >/dev/null 2>&1', 'docker image rm -f "$tag" >/dev/null 2>&1', "trap cleanup EXIT"):
            self.assertIn(f"\n  {line}\n" if line.startswith("docker") else f"\n{line}\n", text)
        # Docker's builder keeps each step of a build, also of one made with --no-cache. The script
        # finds those records by words, and every step of the workshop's recipe holds one of them.
        words = re.findall(r'''^kept_by_the_builder="description~=\\"([^"\\]+)\\""$''', text, re.M)
        self.assertEqual(len(words), 1)
        self.assertIn('\n  docker buildx prune --all --force --filter "$kept_by_the_builder" >/dev/null 2>&1\n', text)
        # The builder is shared with every other project on the machine, and a word finds a record
        # wherever it stands in a description. So no word is only the beginning of a folder's name,
        # and the archive is named with its commit.
        self.assertEqual(words[0].split("|"), ["/opt/workshop/", "systemd/mkosi/archive/$mkosi", "/opt/test-machine", "stage.py pins"])
        commit = names.PINS["mkosi"]
        kept = re.compile(words[0].replace("$mkosi", commit))
        recipe = (names.HOME / "workshop" / "Dockerfile").read_text()
        steps = [line for line in recipe.split("\n") if line.startswith(("COPY ", "RUN ", "WORKDIR ", "ADD "))]
        self.assertEqual(len(steps), 8)
        for step in steps:
            self.assertIsNotNone(kept.search(step), step)
        # A step that fetches leaves a second record, which the builder describes by the address alone.
        fetched = re.findall(r"^ADD .*?(https://\S+)", recipe, re.M)
        self.assertEqual(len(fetched), 1)
        self.assertIsNotNone(kept.search(fetched[0].replace("${MKOSI}", commit)), fetched[0])
        # What another project's build may have left with the builder stays.
        for other in ("[3/6] COPY . /opt/core", "[2/5] COPY ./coredns /opt/coredns", "mount / from exec /bin/sh -c make -C /opt/core-api",
                      "https://github.com/systemd/mkosi/archive/main.tar.gz", "https://github.com/systemd/mkosi/archive/refs/tags/v25.3.tar.gz",
                      "https://github.com/systemd/mkosi/archive/" + "0" * 40 + ".tar.gz", "[4/4] COPY app /srv/app"):
            self.assertIsNone(kept.search(other), other)
        # The commit becomes part of those words, so the script takes it only as hex.
        done, told = staged(pin=lambda text: text.replace("\nmkosi=", "\nmkosi=.|", 1))
        self.assertEqual((done.returncode, told), (1, []))
        self.assertRegex(done.stderr, r"^PROBLEM workshop\.pin's commit of mkosi is not written in hex: \.\|[0-9a-f]{40}\n$")
        # The script ends with the stages' own result, and nothing after them turns a failure into a pass.
        self.assertTrue(text.endswith('exit "$status"\n'))
        self.assertEqual(text.count("status=0"), 1)
        self.assertNotIn("|| true", text)

    def test_the_workshop_is_built_from_two_folders_and_the_pins(self):
        # This folder, and the definition of the core image. The definition reaches the build stage
        # inside the workshop: no container is given a folder of the host.
        build = [line for line in commands() if line.startswith("docker build ")]
        self.assertEqual(len(build), 1)
        self.assertEqual(re.sub(r"\s+", " ", build[0]),
                         'docker build --no-cache --build-arg "BASE=$image" --build-arg "SNAPSHOT=$snapshot" '
                         '--build-arg "MKOSI=$mkosi" --build-arg "MKOSI_SHA256=$mkosi_sha256" --build-context "core=$core" '
                         '--file "$here/workshop/Dockerfile" --tag "$tag" "$here" || problem "the workshop was not built"')
        self.assertIn("\ncore=$here/../../os/core\n", RUN.read_text())
        recipe = (names.HOME / "workshop" / "Dockerfile").read_text()
        self.assertEqual(re.findall(r"^COPY .*$", recipe, re.M),
                         ["COPY ubuntu.conf workshop/setup.sh /opt/workshop/", "COPY --from=core . /opt/workshop/core", "COPY . /opt/test-machine"])
        # Inside the workshop the code reads the copy the recipe made. From a checkout it reads the
        # repository's own folder.
        with mock.patch.object(names, "HOME", names.WORKSHOP_HOME):
            self.assertEqual((names.WORKSHOP_HOME, names.core()), (pathlib.Path("/opt/test-machine"), pathlib.Path("/opt/workshop/core")))
        with mock.patch.object(names, "HOME", pathlib.Path("/a/checkout/tests/machine")):
            self.assertEqual(names.core(), pathlib.Path("/a/checkout/os/core"))
        done, told = staged()
        self.assertRegex(told[0], r"^build --no-cache --build-arg BASE=ubuntu:\S+ --build-arg SNAPSHOT=\d{8}T\d{6}Z --build-arg MKOSI=[0-9a-f]{40} "
                                  r"--build-arg MKOSI_SHA256=[0-9a-f]{64} --build-context core=\S+/tests/machine/\.\./\.\./os/core --file ")
        # A checkout without the definition: the script stops before it asks anything of docker.
        done, told = staged(core=False)
        self.assertEqual((done.returncode, told), (1, []))
        self.assertRegex(done.stderr, r"^PROBLEM the core image's definition is not at \S+/os/core\n$")

    def test_the_script_ends_as_its_stages_did_and_removes_the_run_whatever_happened(self):
        cases = (({}, 0, ["build", "boot"]), ({"workshop": 1}, 1, []), ({"build": 3}, 3, ["build"]),
                 ({"boot": 1}, 1, ["build", "boot"]), ({"boot": 7}, 7, ["build", "boot"]))
        for fails, ending, stages in cases:
            done, told = staged(**fails)
            self.assertEqual(done.returncode, ending, fails)
            # A build that failed is not booted.
            ran = ["build" if "stage.py build" in line else "boot" for line in told if line.startswith("run ")]
            self.assertEqual(ran, stages, fails)
            # The workshop is built first and from nothing. The last things asked of docker remove the run,
            # and what the builder kept of the workshop's build.
            self.assertTrue(told[0].startswith("build --no-cache "), fails)
            self.assertRegex("\n".join(told[-4:]),
                             r"^rm -f (\S+)-build \1-boot \1-out\nvolume rm -f \S+\nimage rm -f temperos-test-machine:\S+\n"
                             r"buildx prune --all --force --filter description~=\"/opt/workshop/\|systemd/mkosi/archive/[0-9a-f]{40}"
                             r"\|/opt/test-machine\|stage\.py pins\"$", fails)
            self.assertEqual("test machine: no problems" in done.stdout, ending == 0, fails)
            self.assertEqual("PROBLEM" in done.stderr, ending != 0, fails)

    def test_the_records_are_never_left_inside_a_git_work_tree(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder).resolve()
            tree, outside = folder / "tree", folder / "outside"
            (tree / ".git").mkdir(parents=True)
            (tree / "docs").mkdir()
            outside.mkdir()
            os.symlink(tree / "docs", outside / "way-in")
            refused = ((str(tree / "records"), tree),                      # a folder that does not exist yet
                       (str(tree / "docs" / "a" / "b"), tree),             # nor do the folders above it
                       (str(tree), tree),                                  # the work tree itself
                       ("records", tree),                                  # written from inside it
                       ("docs/../../tree/records", tree),
                       (str(outside / "way-in" / "records"), outside),     # through a link
                       ("way-in", outside),
                       (str(outside / "new" / ".." / ".." / "tree" / "records"), outside))
            for path, cwd in refused:
                done = run("--out", path, cwd=cwd)
                self.assertEqual(done.returncode, 1, path)
                self.assertRegex(done.stderr, r"^PROBLEM the folder for the records is (inside a git work tree|written without '\.\.')", path)
                self.assertNotIn("docker", done.stderr)
            # Nothing was made on the way to a refusal.
            self.assertEqual(sorted(os.listdir(tree)), [".git", "docs"])
            self.assertEqual(os.listdir(tree / "docs"), [])
            self.assertEqual(sorted(os.listdir(outside)), ["way-in"])
            # A folder outside is taken, and made: the script goes on to look for docker.
            for path, cwd in ((str(outside / "records" / "today"), tree), ("kept", outside)):
                done = run("--out", path, cwd=cwd)
                self.assertEqual((done.returncode, done.stderr), (1, "PROBLEM docker is not found, and the test machine runs in containers\n"), path)
            self.assertTrue((outside / "records" / "today").is_dir() and (outside / "kept").is_dir())

    def test_an_argument_the_script_does_not_know_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            for arguments in (["--no-kvm"], ["--out"], ["--require-kvm", "extra"], ["--require-kvm=no"]):
                done = run(*arguments, cwd=folder)
                self.assertEqual((done.returncode, done.stdout), (2, ""), arguments)
                self.assertTrue(done.stderr.startswith("usage: "))
