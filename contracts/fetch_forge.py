"""Fetch the Forge files temperOS is held to, at the commit in contracts/forge.pin.

    python3 -I contracts/fetch_forge.py

The files go to .forge/<commit>/, which git ignores. Nothing of Forge is committed here.

What is fetched, with git at the pinned commit, so the commit id pins their content:

- the definition of sha256-c14n-v1 (forge-core/docs/fxts/sha256-c14n-v1.md);
- its vectors (forge-core/src/go/c14n/testdata/);
- the governed list of refusal causes (forge-core/contract/lists/c14n-refusals.list.json);
- Forge's Python reader (forge-core/src/python/forge_core/c14n/), the reference where the
  vectors are silent;
- every JSON document in Forge, for the stored spec hashes.

A fetch is all or nothing: it is made in a temporary folder and moved into place only after it
checks out. Run again with the files present and unchanged, it fetches nothing. Files present but
changed, or at another commit, are fetched again. There is no way to skip it: a check that needs
Forge fails when Forge cannot be fetched.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = ROOT / "contracts" / "forge.pin"
CACHE = ROOT / ".forge"

# Gitignore-style patterns for a sparse checkout (non-cone mode).
PATTERNS = [
    "/forge-core/docs/fxts/sha256-c14n-v1.md",
    "/forge-core/src/go/c14n/testdata/",
    "/forge-core/contract/lists/c14n-refusals.list.json",
    "/forge-core/src/python/forge_core/__init__.py",
    "/forge-core/src/python/forge_core/c14n/",
    "*.json",
]

# Files that must be present after the checkout, beyond the JSON documents.
REQUIRED = [
    "forge-core/docs/fxts/sha256-c14n-v1.md",
    "forge-core/src/go/c14n/testdata/vectors.json",
    "forge-core/src/go/c14n/testdata/chars.json",
    "forge-core/src/go/c14n/testdata/generated.json",
    "forge-core/contract/lists/c14n-refusals.list.json",
    "forge-core/src/python/forge_core/__init__.py",
    "forge-core/src/python/forge_core/c14n/__init__.py",
    "forge-core/src/python/forge_core/c14n/reader.py",
]


class Refused(Exception):
    """The fetch, or the files present, do not match the pin."""


def read_pin() -> dict[str, str]:
    pin: dict[str, str] = {}
    for number, line in enumerate(PIN.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep:
            raise Refused(f"{PIN.name} line {number}: expected 'key = value'")
        pin[key.strip()] = value.strip()
    for key in ("repository", "commit", "hashed_documents"):
        if key not in pin:
            raise Refused(f"{PIN.name} names no {key}")
    commit = pin["commit"]
    if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
        raise Refused(f"{PIN.name}: commit must be 40 lower-case hex characters, not {commit!r}")
    if not pin["hashed_documents"].isdigit():
        raise Refused(f"{PIN.name}: hashed_documents must be a number")
    return pin


def git(*args: str, cwd: Path) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        raise Refused(f"git {' '.join(args)}: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout


def hashed_documents(tree: Path) -> list[str]:
    """The JSON documents in the tree that record a spec hash. Read with Python's own JSON
    reader: this count is a cross-check of the fetch, not a use of the form."""
    found = []
    for path in sorted(tree.rglob("*.json")):
        if ".git" in path.relative_to(tree).parts:
            continue
        try:
            value = json.loads(path.read_bytes())
        except ValueError:
            continue
        integrity = value.get("integrity") if isinstance(value, dict) else None
        if isinstance(integrity, dict) and "spec_hash" in integrity:
            found.append(path.relative_to(tree).as_posix())
    return found


def check(tree: Path, pin: dict[str, str]) -> int:
    """Refuse unless the tree is the pinned commit, unchanged, with every file it needs."""
    head = git("rev-parse", "HEAD", cwd=tree).strip()
    if head != pin["commit"]:
        raise Refused(f"the files are at {head}, not at the pinned {pin['commit']}")
    changed = git("status", "--porcelain", "--untracked-files=no", cwd=tree)
    if changed.strip():
        raise Refused("files in the fetched tree were changed:\n" + changed)
    missing = [name for name in REQUIRED if not (tree / name).is_file()]
    if missing:
        raise Refused("missing after the fetch: " + ", ".join(missing))
    count = len(hashed_documents(tree))
    if count != int(pin["hashed_documents"]):
        raise Refused(f"{count} documents record a spec hash; the pin says {pin['hashed_documents']}")
    return count


def fetch(pin: dict[str, str], dest: Path) -> None:
    CACHE.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="fetch-", dir=CACHE))
    try:
        git("init", "--quiet", cwd=work)
        git("remote", "add", "origin", pin["repository"], cwd=work)
        git("config", "core.sparseCheckout", "true", cwd=work)
        git("sparse-checkout", "set", "--no-cone", *PATTERNS, cwd=work)
        git("fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", pin["commit"], cwd=work)
        git("-c", "advice.detachedHead=false", "checkout", "--quiet", "FETCH_HEAD", cwd=work)
        check(work, pin)
        if dest.exists():
            shutil.rmtree(dest)
        work.rename(dest)
    finally:
        if work.exists():
            shutil.rmtree(work)


def main() -> int:
    try:
        pin = read_pin()
        dest = CACHE / pin["commit"]
        if dest.exists():
            try:
                count = check(dest, pin)
                print(f"Forge at {pin['commit'][:12]}: present and unchanged, {count} hashed documents")
                return 0
            except Refused as problem:
                print(f"Forge at {pin['commit'][:12]}: fetched again, because {problem}")
        fetch(pin, dest)
        count = check(dest, pin)
        print(f"Forge at {pin['commit'][:12]}: fetched into {dest.relative_to(ROOT)}, {count} hashed documents")
        return 0
    except Refused as problem:
        print(f"fetch_forge: refused: {problem}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
