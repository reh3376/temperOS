"""Entry point: uv run --offline --project images/tools python images/tools/run.py <command> ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from temperart.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
