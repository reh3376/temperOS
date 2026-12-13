"""Walks images/ and reports every broken law. Exit code 1 when anything is wrong."""

from __future__ import annotations

import json
from pathlib import Path

from .paths import IMAGE_SUFFIXES, PERMANENT_TOPS, Repo
from .record import read_record, record_path, sha256
from .scan import load_terms, scan_text


def check(repo: Repo) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    terms = load_terms()
    if terms is None:
        notes.append("deny-term list not found: only the generic patterns were checked")

    if repo.temp.exists() and not repo.temp_is_ignored():
        problems.append("images/temp/ is not ignored by git")
    tracked = repo.tracked_under_temp()
    if tracked:
        problems.append(f"{len(tracked)} file(s) under images/temp/ are tracked by git")

    def records_of(folder: Path):
        for rec_file in sorted(folder.rglob("*.json")):
            yield rec_file

    # Permanent folders: every image approved, hash matching, and a record beside it.
    known = set()
    for top in PERMANENT_TOPS:
        folder = repo.images / top
        if not folder.is_dir():
            continue
        for file in sorted(folder.rglob("*")):
            if not file.is_file() or file.suffix == ".json":
                continue
            if file.suffix.lower() in IMAGE_SUFFIXES:
                known.add(file)
                rec_path = record_path(file)
                where = repo.rel(file)
                if not rec_path.is_file():
                    problems.append(f"{where}: no record")
                    continue
                try:
                    rec = read_record(rec_path)
                except Exception as err:  # noqa: BLE001 - report, keep walking
                    problems.append(f"{where}: bad record ({err})")
                    continue
                if rec["review"]["state"] != "approved":
                    problems.append(f"{where}: in a permanent folder but {rec['review']['state']}")
                if sha256(file) != rec["sha256"]:
                    problems.append(f"{where}: file does not match its record")
    for top in PERMANENT_TOPS:
        folder = repo.images / top
        if folder.is_dir():
            for rec_file in records_of(folder):
                image = rec_file.with_suffix("")
                if image.suffix in IMAGE_SUFFIXES and not image.exists():
                    problems.append(f"{repo.rel(rec_file)}: record without its image")

    # Image files anywhere else under images/ (outside temp and tools) do not belong.
    for file in sorted(repo.images.rglob("*")):
        rel_parts = file.relative_to(repo.images).parts
        if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES and rel_parts[0] not in (
            *PERMANENT_TOPS, "temp", "tools"
        ):
            problems.append(f"{repo.rel(file)}: image outside the permanent folders")

    # Temp: every candidate has a record and none claims to be approved.
    if repo.temp.is_dir():
        for file in sorted(repo.temp.rglob("*")):
            if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES and not file.name.startswith("_"):
                if not record_path(file).is_file():
                    problems.append(f"temp/{file.relative_to(repo.temp).as_posix()}: no record")
        for rec_file in sorted(repo.temp.rglob("*.json")):
            try:
                rec = read_record(rec_file)
            except Exception as err:  # noqa: BLE001
                problems.append(f"temp/{rec_file.name}: bad record ({err})")
                continue
            if rec["review"]["state"] == "approved":
                problems.append(f"temp/{rec_file.name}: marked approved but still in temp")

    # No private strings or absolute paths in any record, anywhere.
    for rec_file in sorted(repo.images.rglob("*.json")):
        if "tools" in rec_file.relative_to(repo.images).parts[:1]:
            continue
        try:
            text = json.dumps(json.loads(rec_file.read_text(encoding="utf-8")))
        except ValueError:
            continue
        problems.extend(scan_text(text, repo.rel(rec_file), terms))
    return problems, notes
