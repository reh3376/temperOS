"""Keeps private strings out of a public repository.

The word list lives outside the repository, in ~/.config/image-gen/deny-terms.txt
(one term per line, # for comments), because it names people. Generic patterns
(absolute paths, e-mail addresses) are always checked.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

PATTERNS = {
    "absolute path": re.compile(r"(?<![\w.])/(?:Users|home|private|var|tmp|opt|Volumes)/[^\s\"']+"),
    "windows path": re.compile(r"\b[A-Za-z]:\\"),
    "e-mail address": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}


def deny_file() -> Path:
    override = os.environ.get("TEMPERART_DENY_FILE")
    return Path(override) if override else Path.home() / ".config" / "image-gen" / "deny-terms.txt"


def load_terms() -> list[str] | None:
    """The deny terms, or None when the list is missing."""
    path = deny_file()
    if not path.is_file():
        return None
    terms = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(line.lower())
    return terms


def scan_text(text: str, where: str, terms: list[str] | None = None) -> list[str]:
    """Problems found in text. The matched private word is never echoed back."""
    problems = []
    for label, pattern in PATTERNS.items():
        if pattern.search(text):
            problems.append(f"{where}: contains a {label}")
    lowered = text.lower()
    for term in terms if terms is not None else (load_terms() or []):
        if term in lowered:
            problems.append(f"{where}: contains a word from the deny list")
    return problems
