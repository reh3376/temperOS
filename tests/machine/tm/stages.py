"""The stages ./run starts, one after another, each in its own container."""

import sys

USAGE = "usage: stage.py tests | pins <snapshot date> | build <work folder> | boot <work folder> [--require-kvm]"


def main(arguments):
    if arguments == ["tests"]:
        from . import suite
        return 0 if suite.own_tests() else 1
    if len(arguments) == 2 and arguments[0] == "pins":
        from . import pins
        return pins.main(["workshop", arguments[1]])
    if len(arguments) == 2 and arguments[0] == "build":
        from . import build
        return build.main(arguments[1])
    if len(arguments) in (2, 3) and arguments[0] == "boot" and arguments[2:] in ([], ["--require-kvm"]):
        from . import suite
        return suite.main(arguments[1], require_kvm=bool(arguments[2:]))
    print(USAGE, file=sys.stderr)
    return 2
