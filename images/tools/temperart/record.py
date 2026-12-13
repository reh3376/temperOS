"""The record beside each image: <file>.json, written by script and never by hand."""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from .paths import PathError, Repo
from .scan import scan_text

SCHEMA = 1
ITEM_RE = re.compile(r"^ART-\d{1,2}\.\d{1,2}$")
METHODS = ("hand-built-svg", "script", "svg-export", "model")
STATES = ("pending", "approved", "rejected", "superseded")
REQUIRED = (
    "schema", "item", "step", "file", "method", "tool", "seed", "brief", "size",
    "bytes", "sha256", "created", "ai_generated", "third_party", "review",
)


def record_path(file: Path) -> Path:
    return file.with_name(file.name + ".json")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tool_info(repo: Repo, name: str, extra: dict | None = None) -> dict:
    head = repo.git("rev-parse", "HEAD").stdout.strip() or "unknown"
    dirty = bool(repo.git("status", "--porcelain", "--", "images/tools").stdout.strip())
    info = {"name": name, "commit": head, "tools_dirty": dirty}
    info.update(extra or {})
    return info


def new_record(repo: Repo, file: Path, *, item: str, method: str, tool: dict, seed,
               brief: str, size: dict, today: str | None = None) -> dict:
    if not ITEM_RE.match(item):
        raise PathError(f"bad item id: {item!r}")
    if method not in METHODS:
        raise PathError(f"bad method: {method!r}")
    if not brief.strip():
        raise PathError("a brief in words is required")
    return {
        "schema": SCHEMA,
        "item": item,
        "step": file.parent.name,
        "file": file.name,
        "method": method,
        "tool": tool,
        "seed": seed,
        "brief": brief.strip(),
        "size": size,
        "bytes": file.stat().st_size,
        "sha256": sha256(file),
        "created": today or datetime.date.today().isoformat(),
        "ai_generated": method == "model",
        "third_party": [],
        "review": {"state": "pending", "date": None, "note": ""},
    }


def write_record(path: Path, data: dict) -> None:
    """Atomic write: a crash leaves the old record or the new one, never half."""
    problems = validate(data) + scan_text(json.dumps(data), path.name)
    if problems:
        raise PathError("; ".join(problems))
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".rec-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def read_record(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    problems = validate(data)
    if problems:
        raise PathError(f"{path.name}: " + "; ".join(problems))
    return data


def validate(data: dict) -> list[str]:
    problems = [f"missing field {key}" for key in REQUIRED if key not in data]
    if problems:
        return problems
    if data["schema"] != SCHEMA:
        problems.append("unknown schema")
    if data["review"].get("state") not in STATES:
        problems.append("bad review state")
    if not re.fullmatch(r"[0-9a-f]{64}", str(data["sha256"])):
        problems.append("bad sha256")
    if data["ai_generated"] != (data["method"] == "model"):
        problems.append("ai_generated disagrees with method")
    return problems
