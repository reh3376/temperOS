"""Ubuntu's names (ubuntu.conf) and the pins (workshop.pin), read from the files beside this package, and
where the core image's definition and its mkosi are."""

import pathlib
import shlex

HOME = pathlib.Path(__file__).resolve().parent.parent


def assignments(path):
    """The NAME=value lines of a file, each value one shell word."""
    found = {}
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, equals, value = line.partition("=")
        words = shlex.split(value)
        if not equals or len(words) != 1 or name in found:
            raise ValueError(f"{path}: not one assignment: {line!r}")
        found[name] = words[0]
    return found


UBUNTU = assignments(HOME / "ubuntu.conf")
PINS = assignments(HOME / "workshop.pin")
WORKSHOP_HOME = pathlib.Path("/opt/test-machine")


def core():
    """The core image's definition, `os/core/` of the repository. The workshop is built from this
    folder and not from the whole repository, so its recipe puts a copy of the definition at
    /opt/workshop/core. Run from a checkout, the folder itself is read."""
    return pathlib.Path("/opt/workshop/core") if HOME == WORKSHOP_HOME else HOME.parent.parent / "os" / "core"


def mkosi():
    """The mkosi that builds the core image: upstream's source at the commit of workshop.pin,
    unpacked by the workshop's recipe under a folder that carries the commit in its name."""
    return pathlib.Path(f"/opt/mkosi-{PINS['mkosi']}/bin/mkosi")


def archive_url(snapshot):
    return UBUNTU["ARCHIVE_URL"] % snapshot


def archive_lists(snapshot):
    """What the name of every index file apt keeps begins with, for this snapshot."""
    return UBUNTU["ARCHIVE_LISTS"] % snapshot
