"""Ubuntu's names (ubuntu.conf) and the two pins (workshop.pin), read from the files beside this package."""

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


def archive_url(snapshot):
    return UBUNTU["ARCHIVE_URL"] % snapshot


def archive_lists(snapshot):
    """What the name of every index file apt keeps begins with, for this snapshot."""
    return UBUNTU["ARCHIVE_LISTS"] % snapshot
