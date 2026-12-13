"""The owner's decisions: mark a candidate, and the approval mover.

Only the agent that started the work runs `approve`, and only after the owner has
said approve for that file. The image-generator never runs `mark` or `approve`.
"""

from __future__ import annotations

import datetime
import os
import shutil
import tempfile
from pathlib import Path

from .paths import PathError, Repo
from .record import read_record, record_path, sha256, write_record


def mark(repo: Repo, path: Path, state: str, note: str) -> None:
    if state not in ("rejected", "superseded"):
        raise PathError("mark takes rejected or superseded")
    if not note.strip():
        raise PathError("a note is required")
    file = repo.resolve_in_temp(path)
    rec = read_record(record_path(file))
    if rec["review"]["state"] != "pending":
        raise PathError(f"{file.name} is {rec['review']['state']}, not pending")
    rec["review"] = {"state": state, "date": datetime.date.today().isoformat(), "note": note.strip()}
    write_record(record_path(file), rec)


def _copy_atomic(src: Path, dst: Path) -> None:
    fd, tmp = tempfile.mkstemp(dir=dst.parent, prefix=".cp-", suffix=".tmp")
    os.close(fd)
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def approve_one(repo: Repo, path: Path, dest_dir: Path, note: str) -> str:
    """Moves an image and its record together. Safe to run again after a crash."""
    src = repo.resolve_in_temp(path)  # works on a rerun too, after the originals are gone
    rec_src = record_path(src)
    dst = dest_dir / src.name
    rec_dst = record_path(dst)

    # Finished earlier? Then only clean up what is left of the originals.
    if rec_dst.exists() and dst.exists():
        done = read_record(rec_dst)
        if done["review"]["state"] == "approved" and sha256(dst) == done["sha256"]:
            for left in (src, rec_src):
                if left.exists():
                    if left is src and sha256(left) != done["sha256"]:
                        raise PathError(f"{left.name} differs from the approved file")
                    left.unlink()
            return "already approved"

    if not src.exists() or not rec_src.exists():
        raise PathError("the image and its record must both be in temp")
    rec = read_record(rec_src)
    if rec["review"]["state"] != "pending":
        raise PathError(f"{src.name} is {rec['review']['state']}, not pending")
    if sha256(src) != rec["sha256"]:
        raise PathError(f"{src.name} changed after its record was made")
    if dst.exists() and sha256(dst) != rec["sha256"]:
        raise PathError(f"{dst.name} already exists in the destination and differs")
    if not note.strip():
        raise PathError("a note is required")

    dest_dir.mkdir(parents=True, exist_ok=True)
    _copy_atomic(src, dst)
    if sha256(dst) != rec["sha256"]:
        dst.unlink()
        raise PathError("the copy did not match; nothing was approved")
    rec["review"] = {"state": "approved", "date": datetime.date.today().isoformat(), "note": note.strip()}
    write_record(rec_dst, rec)
    src.unlink()
    rec_src.unlink()
    return "approved"


def approve(repo: Repo, paths: list[Path], dest_rel: str, note: str, owner_approved: bool) -> list[str]:
    if not owner_approved:
        raise PathError("approve needs --owner-approved: only after the owner has approved these files")
    dest_dir = repo.permanent_dir(dest_rel)
    return [f"{Path(p).name}: {approve_one(repo, Path(p), dest_dir, note)}" for p in paths]
