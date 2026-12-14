#!/usr/bin/env python3
"""One stage of the test machine, run inside the workshop container by ./run.

    python3 -I stage.py tests                   the judge's own tests alone: no machine, no container
    python3 -I stage.py pins <snapshot date>    hold the workshop to the snapshot (while it is built)
    python3 -I stage.py build <work folder>     the build stage: keys, images, key stores
    python3 -I stage.py boot <work folder>      the boot stage: the judge's own tests, the boots, the verdicts

Python is started with -I, which leaves this folder off the import path, so it is put there here.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from tm import stages  # noqa: E402

if __name__ == "__main__":
    sys.exit(stages.main(sys.argv[1:]))
