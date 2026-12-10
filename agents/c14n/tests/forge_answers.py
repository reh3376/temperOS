"""Forge's answer for each document, from Forge's own Python reader at the pinned commit.

    python3 -I -B forge_answers.py <forge-core/src/python in the fetched tree>

One document per line on standard input, in hex. One answer per line on standard output:
"read <canonical bytes in hex> <digest> <spec hash>" or "refused <cause>". The Rust tests
(src/tests/compare.rs) run it once, for every document they compare. Anything else Forge's reader
raises stops the run, and the tests fail with it.
"""

import sys

sys.path.insert(0, sys.argv[1])

from forge_core import c14n  # noqa: E402  (the path is given at run time)
from forge_core.c14n.reader import Refused  # noqa: E402


def main() -> None:
    answers = []
    for line in sys.stdin.read().splitlines():
        try:
            document = c14n.read(bytes.fromhex(line))
        except Refused as refused:
            answers.append(f"refused {refused.cause}")
        else:
            answers.append(f"read {document.canonical.hex()} {document.digest} {document.spec_hash}")
    sys.stdout.write("".join(answer + "\n" for answer in answers))


main()
