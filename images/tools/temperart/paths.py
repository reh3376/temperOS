"""Path rules. This is the only module that decides where files may be read or written.

Laws held here: candidates are written only under images/temp/<step>/, and
approved files are filed only under the permanent folders listed below.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

STEP_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,95}$")
SEGMENT_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
IMAGE_SUFFIXES = {".png", ".svg", ".ico", ".jpg", ".jpeg", ".webp", ".gif"}
# The folders for approved art, as listed in images/temper_images.md.
PERMANENT_TOPS = ("brand", "boot", "desktop", "kiosk", "icons", "web", "screensaver")


class PathError(Exception):
    """A path broke a rule. The command stops and nothing is written."""


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


class Repo:
    def __init__(self, root: str | Path | None = None):
        if root is None:
            root = os.environ.get("TEMPERART_REPO")
        if root is None:
            here = Path(__file__).resolve().parent
            out = run(["git", "rev-parse", "--show-toplevel"], cwd=here)
            if out.returncode != 0:
                raise PathError("not inside a git repository")
            root = out.stdout.strip()
        self.root = Path(root).resolve()
        self.images = self.root / "images"
        self.temp = self.images / "temp"

    # ---- reading git state -------------------------------------------------
    def git(self, *args: str) -> subprocess.CompletedProcess:
        return run(["git", *args], cwd=self.root)

    def temp_is_ignored(self) -> bool:
        return self.git("check-ignore", "-q", "images/temp/x").returncode == 0

    def tracked_under_temp(self) -> list[str]:
        out = self.git("ls-files", "--", "images/temp")
        return [line for line in out.stdout.splitlines() if line]

    # ---- candidates --------------------------------------------------------
    def candidate_dir(self, step: str, create: bool = True) -> Path:
        if not STEP_RE.match(step):
            raise PathError(f"bad step name: {step!r}")
        if not self.temp_is_ignored():
            raise PathError("images/temp/ is not ignored by git; refusing to write")
        if self.temp.is_symlink() or (self.temp / step).is_symlink():
            raise PathError("images/temp or the step folder is a symlink")
        path = self.temp / step
        if create:
            path.mkdir(parents=True, exist_ok=True)
        self._inside(path, self.temp)
        return path

    def candidate_path(self, step: str, name: str, aux: bool = False) -> Path:
        pattern = NAME_RE if not aux else re.compile(r"^_[a-z0-9._-]{1,95}$")
        if not pattern.match(name):
            raise PathError(f"bad file name: {name!r}")
        path = self.candidate_dir(step) / name
        if path.exists() or path.is_symlink():
            raise PathError(f"{name} already exists; a change is a new file")
        self._inside(path.parent, self.temp)
        return path

    def resolve_in_temp(self, given: str | Path) -> Path:
        """An existing file the caller named, which must sit directly in a step folder."""
        raw = Path(given)
        if raw.is_symlink():
            raise PathError("symlinks are not accepted")
        path = raw.resolve()
        self._inside(path, self.temp)
        if path.parent.parent != self.temp.resolve():
            raise PathError("the file must sit directly in images/temp/<step>/")
        return path

    # ---- permanent folders -------------------------------------------------
    def permanent_dir(self, rel: str) -> Path:
        parts = Path(rel).parts
        if not parts or Path(rel).is_absolute() or ".." in parts:
            raise PathError(f"bad destination: {rel!r}")
        if parts[0] not in PERMANENT_TOPS:
            raise PathError(f"destination must start with one of {', '.join(PERMANENT_TOPS)}")
        if not all(SEGMENT_RE.match(p) for p in parts):
            raise PathError(f"bad destination segment in {rel!r}")
        path = self.images.joinpath(*parts)
        self._inside(path, self.images)
        return path

    def rel(self, path: Path) -> str:
        return path.resolve().relative_to(self.images.resolve()).as_posix()

    @staticmethod
    def _inside(path: Path, parent: Path) -> None:
        try:
            path.resolve().relative_to(parent.resolve())
        except ValueError:
            raise PathError(f"{path} is outside {parent}") from None
