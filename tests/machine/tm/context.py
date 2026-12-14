"""What the judge's own tests are given from outside the container: the text of the CI workflow."""

from . import names

WORKFLOW = None


def workflow():
    """The CI workflow's text. ./run passes it in on standard input, because the workshop holds
    this folder and not the whole repository. Run from a checkout, the file itself is read."""
    if WORKFLOW:
        return WORKFLOW
    return (names.HOME.parent.parent / ".github/workflows/ci.yml").read_text()
