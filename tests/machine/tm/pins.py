"""Holds what was installed to the pins: the archive snapshot's date and nothing else (ADR-066, L8).

Run as `stage.py pins <date>` while the workshop is built, and called by the
build stage for the image mkosi made. Everything checked is also printed.
"""

import datetime
import hashlib
import json
import pathlib
import re
import subprocess

from . import names

LISTS = pathlib.Path("/var/lib/apt/lists")
NOT_INDEXES = {"lock", "partial", "auxfiles"}
# Where the workshop's recipe leaves the archive of mkosi's source that it fetched.
MKOSI_ARCHIVE = pathlib.Path("/opt/workshop/mkosi.tar.gz")


def snapshot_problems(date, now):
    """A snapshot date must be written one way and lie in the past: the service serves a date in
    the future as today, without an error."""
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", date):
        return [f"the snapshot date {date!r} is not written as 20261212T000000Z"]
    try:
        when = datetime.datetime.strptime(date, "%Y%m%dT%H%M%SZ")
    except ValueError:
        return [f"the snapshot date {date!r} is not a date"]
    if when >= now:
        return [f"the snapshot date {date} is not in the past"]
    return []


def lists_problems(file_names, snapshot):
    """Every index apt holds was fetched from the snapshot, and all three suites are there."""
    prefix = names.archive_lists(snapshot)
    problems = [f"apt read an index that is not the snapshot's: {name}"
                for name in sorted(file_names) if name not in NOT_INDEXES and not name.startswith(prefix)]
    for suite in names.UBUNTU["ARCHIVE_SUITES"].split():
        if f"{prefix}dists_{suite}_InRelease" not in file_names:
            problems.append(f"apt holds no index of {suite} from the snapshot")
    return problems


def read_policy(text):
    """`apt-cache policy` output as a list, one entry for each package asked about, in order:
    (installed, candidate, {version: [where it can be had from]})."""
    blocks, block, version = [], None, None
    for line in text.splitlines():
        if re.fullmatch(r"\S+:", line):
            block = {"installed": None, "candidate": None, "versions": {}}
            blocks.append(block)
            version = None
        elif block is None:
            continue
        elif line.startswith("  Installed: "):
            block["installed"] = line.removeprefix("  Installed: ")
        elif line.startswith("  Candidate: "):
            block["candidate"] = line.removeprefix("  Candidate: ")
        elif (found := re.fullmatch(r" (?:\*\*\*|   ) (\S+) -?[0-9]+(?: \(phased [0-9]+%\))?", line)):
            version = found.group(1)
            block["versions"][version] = []
        elif version is not None and (found := re.fullmatch(r" {8}-?[0-9]+ (.+)", line)):
            block["versions"][version].append(found.group(1))
    return [(b["installed"], b["candidate"], b["versions"]) for b in blocks]


def version_problems(package, version, candidate, versions, snapshot):
    """One package at one version: it is the snapshot's candidate, and the snapshot offers it."""
    url = names.archive_url(snapshot).rstrip("/") + " "
    problems = []
    if version != candidate:
        problems.append(f"{package} is {version}, and the snapshot's is {candidate}")
    sources = versions.get(version, [])
    if not any(source.startswith(url) for source in sources):
        problems.append(f"{package} {version} is not offered by the snapshot")
    for where in versions.values():
        for source in where:
            if not source.startswith(url) and source != "/var/lib/dpkg/status":
                problems.append(f"{package} is also offered from somewhere else: {source}")
    return problems


def policy(packages):
    """Asks apt about each package, in runs of two hundred."""
    answers = []
    for start in range(0, len(packages), 200):
        some = packages[start:start + 200]
        text = subprocess.run(["apt-cache", "policy", *some], check=True, capture_output=True, text=True).stdout
        read = read_policy(text)
        if len(read) != len(some):
            raise RuntimeError(f"apt answered for {len(read)} of {len(some)} packages")
        answers.extend(read)
    return answers


def show(title, versions):
    """Prints every version, several to a line."""
    print(f"{title}: {len(versions)} packages")
    line = " "
    for package, version in sorted(versions.items()):
        word = f" {package}={version}"
        if len(line) + len(word) > 150:
            print(line)
            line = " "
        line += word
    if line.strip():
        print(line)


def held_to_snapshot(versions, snapshot):
    """The problems of a set of {package: version}, asked of the workshop's apt."""
    wanted = sorted(versions)
    problems = []
    for package, (_, candidate, offered) in zip(wanted, policy(wanted)):
        problems += version_problems(package, versions[package], candidate, offered, snapshot)
    return problems


def workshop_problems(snapshot):
    problems = snapshot_problems(snapshot, datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None))
    problems += lists_problems({path.name for path in LISTS.iterdir()}, snapshot)
    listed = subprocess.run(["dpkg-query", "-W", "-f", "${binary:Package}\t${Version}\t${db:Status-Abbrev}\n"],
                            check=True, capture_output=True, text=True).stdout
    installed = {}
    for line in listed.splitlines():
        package, version, status = line.split("\t")
        if status.strip() != "ii":
            problems.append(f"{package} is half installed ({status.strip()})")
        installed[package] = version
    problems += held_to_snapshot(installed, snapshot)
    show("the workshop", installed)
    guest = {}
    for deb in sorted(pathlib.Path("/opt/guest/debs").glob("*.deb")):
        fields = subprocess.run(["dpkg-deb", "-f", str(deb), "Package", "Version", "Architecture"],
                                check=True, capture_output=True, text=True).stdout
        field = dict(line.split(": ", 1) for line in fields.splitlines())
        guest[f"{field['Package']}:{field['Architecture']}"] = field["Version"]
    if len(guest) < 6:
        problems.append(f"only {len(guest)} guest packages were fetched")
    problems += held_to_snapshot(guest, snapshot)
    show("for the guest, unpacked and never run here", guest)
    return problems


def mkosi_problems(archive, program, pin):
    """The mkosi that builds the core image is the pinned one. Docker's builder was told the hash
    and is not taken at its word: the archive it fetched is hashed again here, and the program
    must stand in the folder that carries the pinned commit in its name."""
    if not archive.is_file():
        return [f"the archive of mkosi's source is not at {archive}"]
    problems = []
    held = hashlib.sha256(archive.read_bytes()).hexdigest()
    if held != pin:
        problems.append(f"the archive of mkosi's source has the sha256 {held}, and workshop.pin says {pin}")
    if not program.is_file():
        problems.append(f"no mkosi was unpacked at the pinned commit: {program}")
    return problems


def fetch_problems(log, snapshot):
    """What mkosi's own apt printed: it fetched, from the snapshot only, and no fetch failed.
    mkosi's `apt-get update` ends with success after a failed fetch, so its output is read."""
    problems = []
    url = names.archive_url(snapshot).rstrip("/")
    fetched = re.findall(r"^(?:Get|Hit|Ign|Err):[0-9]+ (\S+)", log, re.M)
    if not fetched:
        problems.append("mkosi's output shows no fetch at all")
    for where in sorted(set(fetched)):
        if where != url:
            problems.append(f"mkosi's apt fetched from {where}")
    if re.search(r"^(?:Err:|W: Failed to fetch|E: )", log, re.M):
        problems.append("mkosi's apt reported a failed fetch")
    return problems


def unanswered(output):
    """One line for apt's output when every fetch that failed is one the archive refused with a 5xx
    answer or never answered, and None otherwise. apt asks once for such a file, whatever its
    retry setting (the model, section 10), so the run passes only by running again. A 404 or a
    wrong hash among the failures means reading the record, and no line is made. The set-up's
    shell makes the same line from the same pattern."""
    failed = re.findall(r"^[EW]: Failed to fetch .*$", output, re.M)
    silent = [line for line in failed if re.search(names.UBUNTU["APT_NO_ANSWER"], line)]
    if not silent or len(silent) != len(failed):
        return None
    first = re.sub(r"^[EW]: Failed to fetch [^ ]+  ", "", silent[0])
    first = re.sub(r"  +", " ", re.sub(r":$", "", re.sub(r" \[IP: [^]]*\]$", "", first)))
    return f"PROBLEM the archive did not answer. Fetches that failed: {len(silent)}. The first: {first}. Run again once it answers"


def image_problems(manifest, log, lists, snapshot, title="the stand-in image"):
    """The image mkosi built: every package in it is the snapshot's, and apt read nothing else.

    `manifest` is mkosi's JSON manifest, `log` its output and `lists` the names of the index
    files its apt kept. `title` names the image where its packages are printed."""
    problems = lists_problems(lists, snapshot) + fetch_problems(log, snapshot)
    packages = {}
    for package in json.loads(manifest)["packages"]:
        name = package["name"] if package["architecture"] == "all" else f"{package['name']}:{package['architecture']}"
        packages[name] = package["version"]
    if len(packages) < 50:
        problems.append(f"the image's manifest lists only {len(packages)} packages")
    problems += held_to_snapshot(packages, snapshot)
    show(title, packages)
    return problems


def main(arguments):
    snapshot = arguments[1]
    if snapshot != names.PINS["snapshot"]:
        print(f"PROBLEM the workshop was built for {snapshot}, and workshop.pin says {names.PINS['snapshot']}")
        return 1
    problems = workshop_problems(snapshot)
    mkosi = mkosi_problems(MKOSI_ARCHIVE, names.mkosi(), names.PINS["mkosi_sha256"])
    if not mkosi:
        said = subprocess.run([names.mkosi(), "--version"], capture_output=True, text=True)
        print(f"the core image's mkosi, upstream's commit {names.PINS['mkosi']}: {(said.stdout + said.stderr).strip()}")
        if said.returncode != 0:
            mkosi.append(f"the pinned mkosi does not start: it ended with {said.returncode}")
    problems += mkosi
    for problem in problems:
        print(f"PROBLEM {problem}")
    if problems:
        print(f"the workshop is not held to its pins: {len(problems)} problems")
        return 1
    print(f"the workshop is held to the snapshot of {snapshot}, and its mkosi to the pinned commit")
    return 0
