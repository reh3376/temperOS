"""The index of the approved artwork: images/index.json.

images/pieces.json is kept by hand. It has one entry for each piece: its name, its type, what it
shows and where it is meant to be used. This script joins that list with the record beside each
file and with the files themselves, and writes the index. No fact is typed twice: each comes from
the list, from a record, from the file, or from the files that name the image.

    python3 -I images/tools/build_index.py write    make images/index.json again
    python3 -I images/tools/build_index.py check    exit 1 when a law is broken or the index is out of date

Standard library only, so it runs before a push and in CI with nothing installed. It reads the
files that git tracks and no others, so it says here what it says on a fresh checkout. The laws
are written in images/temper_images.md, under "The index of the pieces".
"""

from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from temperart.paths import IMAGE_SUFFIXES, PERMANENT_TOPS, Repo  # noqa: E402
from temperart.record import read_record, record_path  # noqa: E402
from temperart.scan import load_terms, scan_text  # noqa: E402

SCHEMA = 1
LIST, INDEX = "pieces.json", "index.json"
IN_WORDS = ("dir", "stem", "name", "type", "description", "use")
MAY_HAVE = ("set", "note")
ABOUT = (
    "Made by images/tools/build_index.py from images/pieces.json, the record beside each file, "
    "the files themselves and the files that name them. Do not edit it: change the list or the "
    "art, then run the script."
)

# What a file's name may say after its piece's stem. A word that is not listed here makes the
# name no piece's, and the check says so: a new word is added on purpose, not by a typing slip.
THEMES = ("dark", "light")
SHAPES = {"16x9": (16, 9), "16x10": (16, 10), "5x4": (5, 4)}
WORDS = ("mono", "symbolic", "still", "loop", "banner", "welcome", "installing", "done", "error")

# A path under images/ as a file outside it would write it: from the root, by way of ../, or after
# a variable that holds the root, as in $ROOT/images/ and ${ROOT}/images/. The same words inside
# another folder, as in docs/images/, are not this folder: the first group then holds its last letter.
NAMED = re.compile(r"(\$\{?\w+\}?/|[\w-]/)?(?<![\w.-])(images/[A-Za-z0-9._/-]+)")
MOVES = re.compile(r"<(?:animate|animateTransform|animateMotion|set)\b")


def said_by_name(name: str, stem: str) -> dict | None:
    """What a file's name says beyond the stem of a piece, or None when it is not that piece's."""
    if name == stem:
        rest = []
    elif name.startswith(stem + "-"):
        rest = name[len(stem) + 1:].split("-")
    else:
        return None
    said = {"theme": None, "shape": None, "pixels": None, "words": []}
    for token in rest:
        if token in THEMES and said["theme"] is None:
            said["theme"] = token
        elif token in SHAPES and said["shape"] is None:
            said["shape"] = token
        elif re.fullmatch(r"\d+(x\d+)?", token) and said["pixels"] is None:
            width, _, height = token.partition("x")
            said["pixels"] = (int(width), int(height or width))
        elif token in WORDS and token not in said["words"]:
            said["words"].append(token)
        else:
            return None
    return said


def png_facts(data: bytes) -> tuple[str, bool, tuple[int, int]]:
    """A PNG's top-left pixel as #rrggbbaa, whether the file is an animated one, and its size.

    Reads the two kinds the art tools write, 8-bit RGB and 8-bit RGBA, and refuses any other.
    The first pixel of the first row is stored as it is under every row filter, because each
    filter predicts it from pixels to the left of it and above it, and there are none.
    """
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    at, packed, moves, kind, size = 8, b"", False, None, (0, 0)
    while at + 8 <= len(data):
        length, name = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + length]
        if name == b"IHDR":
            size, kind = struct.unpack(">II", body[:8]), struct.unpack(">BB", body[8:10])
        elif name == b"acTL":
            moves = True
        elif name == b"IDAT":
            packed += body
        at += 12 + length
    if kind not in ((8, 2), (8, 6)):
        raise ValueError(f"bit depth and colour type {kind} are not read here")
    channels = 3 if kind == (8, 2) else 4
    row = zlib.decompressobj().decompress(packed, 1 + channels)
    if len(row) != 1 + channels:
        raise ValueError("no first pixel")
    pixel = row[1:] + (b"\xff" if channels == 3 else b"")
    return "#" + pixel.hex(), moves, size


def listed(repo: Repo) -> list[str]:
    """Every file that git tracks and that is on disk, as a path from the repository's root.

    A file that git does not track is not read. So the index is the same here and on a fresh
    checkout, and it never holds the name of a file that is not committed with it.
    """
    out = repo.git("ls-files", "-z")
    if out.returncode != 0:
        raise SystemExit("build_index: git could not list the files: " + out.stderr.strip())
    return sorted(path for path in out.stdout.split("\0") if path and (repo.root / path).is_file())


def uses(repo: Repo, files: list[str]) -> dict[str, list[str]]:
    """For each path under images/ that a file outside images/ names: the files that name it.

    A path is kept without images/ before it and without a full stop or a slash after it.
    """
    found: dict[str, set[str]] = {}
    for path in files:
        if path.startswith("images/"):
            continue
        try:
            text = (repo.root / path).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for before, named in NAMED.findall(text):
            if before and not before.startswith("$"):
                continue
            found.setdefault(named.rstrip("./")[len("images/"):], set()).add(path)
    return {named: sorted(by) for named, by in found.items()}


def number(value: float) -> float:
    """A size as the records write it, without the .0 of a whole number."""
    return int(value) if float(value).is_integer() else value


def read_list(repo: Repo) -> tuple[dict, list[str]]:
    """The hand-kept list, and what is wrong with it."""
    path = repo.images / LIST
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        return {"types": {}, "pieces": []}, [f"{LIST}: cannot be read ({err})"]
    problems = []
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        return {"types": {}, "pieces": []}, [f"{LIST}: unknown schema"]
    types, pieces = data.get("types"), data.get("pieces")
    if not isinstance(types, dict) or not isinstance(pieces, list):
        return {"types": {}, "pieces": []}, [f"{LIST}: needs types and pieces"]
    sound, seen = [], set()
    for at, piece in enumerate(pieces):
        where = f"{LIST}: piece {at + 1}"
        if not isinstance(piece, dict):
            problems.append(f"{where} is not an entry")
            continue
        where = f"{LIST}: {piece.get('dir')}/{piece.get('stem')}"
        wrong = [key for key in IN_WORDS if not isinstance(piece.get(key), str) or not piece[key].strip()]
        wrong += [key for key in MAY_HAVE if key in piece and (not isinstance(piece[key], str) or not piece[key].strip())]
        wrong += [key for key in piece if key not in IN_WORDS + MAY_HAVE]
        if wrong:
            problems.append(f"{where}: missing, empty or unknown: {', '.join(sorted(set(wrong)))}")
            continue
        if piece["dir"].split("/")[0] not in PERMANENT_TOPS:
            problems.append(f"{where}: is not in a folder for approved art")
        if piece["type"] not in types:
            problems.append(f"{where}: unknown type {piece['type']}")
        if (piece["dir"], piece["stem"]) in seen:
            problems.append(f"{where}: is listed twice")
            continue
        seen.add((piece["dir"], piece["stem"]))
        sound.append(piece)
    return {"types": types, "pieces": sound}, problems


def build(repo: Repo) -> tuple[dict, list[str], list[str]]:
    """The index, what is wrong, and notes. The index is made even when something is wrong."""
    notes: list[str] = []
    listing, problems = read_list(repo)
    files = listed(repo)
    named = uses(repo, files)
    tops = tuple(f"images/{top}/" for top in PERMANENT_TOPS)
    here = {path[len("images/"):] for path in files if path.startswith(tops)}
    records = {path for path in here if path.endswith(".json") and path[: -len(".json")] in here}
    alone = {path for path in here - records
             if path.endswith(".json") and "." + path[: -len(".json")].rpartition(".")[2] in IMAGE_SUFFIXES}
    problems += [f"{path}: is a record without its image" for path in alone]
    art = sorted(here - records - alone)
    for path, users in sorted(named.items()):
        if path in here or path.split("/")[0] not in PERMANENT_TOPS:
            continue
        folder = any(filed.startswith(path + "/") for filed in here)
        said = (f"names the folder images/{path}: a folder puts no file in use" if folder
                else f"names images/{path}, which is not a filed file")
        notes += [f"{user}: {said}" for user in users]

    by_dir: dict[str, list[dict]] = {}
    for piece in listing["pieces"]:
        by_dir.setdefault(piece["dir"], []).append(piece)
    holds: dict[tuple[str, str], list[dict]] = {(p["dir"], p["stem"]): [] for p in listing["pieces"]}

    for path in art:
        folder, _, name = path.rpartition("/")
        stem, _, suffix = name.rpartition(".")
        claims = [(piece, said) for piece in by_dir.get(folder, [])
                  if (said := said_by_name(stem, piece["stem"])) is not None]
        if len(claims) != 1:
            whose = ", ".join(f"{p['dir']}/{p['stem']}" for p, _ in claims) or "no piece"
            problems.append(f"{path}: belongs to {whose}, not to exactly one piece")
            continue
        piece, said = claims[0]
        full = repo.images / path
        data = full.read_bytes()
        entry = {
            "path": path, "format": suffix, "theme": said["theme"],
            "variant": "-".join(said["words"]) or None, "shape": said["shape"],
            "width": None, "height": None, "bytes": len(data), "kind": "document", "from": None,
            "animated": None, "corner": None, "in_use": named.get(path, []),
        }
        holds[(piece["dir"], piece["stem"])].append(entry)
        if "." + suffix not in IMAGE_SUFFIXES:
            if said["theme"] or said["shape"] or said["pixels"] or said["words"]:
                problems.append(f"{path}: is not an image, and its name says more than its piece's")
            continue
        if path + ".json" not in records:
            problems.append(f"{path}: has no record")
            continue
        try:
            record = read_record(record_path(full))
        except Exception as err:  # noqa: BLE001 - whatever is wrong with the record, say it and keep walking
            problems.append(f"{path}: its record cannot be read ({err})")
            continue
        if record["review"]["state"] != "approved":
            problems.append(f"{path}: is in a folder for approved art, and its record says {record['review']['state']}")
        if hashlib.sha256(data).hexdigest() != record["sha256"]:
            problems.append(f"{path}: does not match its record")
        entry["width"], entry["height"] = number(record["size"]["width"]), number(record["size"]["height"])
        entry["kind"] = "export" if record["method"] == "svg-export" else "master"
        entry["_sha"], entry["_source"] = record["sha256"], record["tool"].get("source_sha256")
        entry["_item"] = record["item"]
        if said["pixels"] and said["pixels"] != (entry["width"], entry["height"]):
            problems.append(f"{path}: its name says {said['pixels'][0]} by {said['pixels'][1]}, "
                            f"and its record says {entry['width']} by {entry['height']}")
        if said["shape"]:
            wide, high = SHAPES[said["shape"]]
            if entry["width"] * high != entry["height"] * wide:
                problems.append(f"{path}: its name says {said['shape']}, "
                                f"and its record says {entry['width']} by {entry['height']}")
        if suffix == "png":
            try:
                entry["corner"], entry["animated"], size = png_facts(data)
            except (ValueError, struct.error, zlib.error) as err:
                problems.append(f"{path}: its first pixel cannot be read ({err})")
            else:
                if size != (entry["width"], entry["height"]):
                    problems.append(f"{path}: is {size[0]} by {size[1]}, "
                                    f"and its record says {entry['width']} by {entry['height']}")
        elif suffix == "svg":
            entry["animated"] = bool(MOVES.search(data.decode("utf-8", "replace")))
        else:
            entry["animated"] = False

    pieces = []
    for piece in sorted(listing["pieces"], key=lambda p: (p["dir"], p["stem"])):
        entries = sorted(holds[(piece["dir"], piece["stem"])], key=lambda e: e["path"])
        ident = f"{piece['dir']}/{piece['stem']}"
        if not entries:
            problems.append(f"{LIST}: {ident}: has no file")
            continue
        for entry in entries:
            if entry["kind"] == "export":
                masters = [e["path"] for e in entries if e.get("_sha") == entry["_source"] and e is not entry]
                if masters:
                    entry["from"] = masters[0]
                else:
                    problems.append(f"{entry['path']}: is an export of a file that is not filed with its piece")
        made = {"id": ident, "name": piece["name"], "type": piece["type"],
                "description": piece["description"], "use": piece["use"],
                "set": piece.get("set"), "note": piece.get("note"),
                "items": sorted({e["_item"] for e in entries if "_item" in e}),
                "themes": sorted({e["theme"] for e in entries if e["theme"]}),
                "formats": sorted({e["format"] for e in entries}),
                "png_sizes": [f"{w}x{h}" for w, h in sorted({(e["width"], e["height"]) for e in entries if e["format"] == "png" and e["width"]})],
                "in_use": sorted({user for e in entries for user in e["in_use"]}),
                "files": [{key: value for key, value in e.items() if not key.startswith("_")} for e in entries]}
        pieces.append(made)

    # The index holds no total. Two changes made apart that each raise a total by one change its
    # line alike, git merges the two without a conflict, and the merged total is one short.
    index = {"schema": SCHEMA, "about": ABOUT, "types": listing["types"], "pieces": pieces}
    terms = load_terms()
    if terms is None:
        notes.append("the private word list is not on this machine: only the general patterns were looked for")
    try:
        typed = (repo.images / LIST).read_text(encoding="utf-8")
    except (OSError, ValueError):
        typed = ""  # read_list has said that the list cannot be read
    for name, text in ((LIST, typed), (INDEX, dump(index))):
        problems += scan_text(text, name, terms or [])
    return index, sorted(set(problems)), notes


def totals(index: dict) -> str:
    """How much the index holds, for a person to read. The numbers are counted and never stored."""
    files = [entry for piece in index["pieces"] for entry in piece["files"]]
    return f"{len(index['pieces'])} pieces, {len(files)} files, {sum(1 for entry in files if entry['in_use'])} in use"


def dump(index: dict) -> str:
    """The index as text: valid JSON, one line for each file, so a change reads as a short diff."""
    def line(value) -> str:
        return json.dumps(value, ensure_ascii=False)

    out = ["{", f'  "schema": {line(index["schema"])},', f'  "about": {line(index["about"])},', '  "types": {']
    types = sorted(index["types"].items())
    out += [f"    {line(key)}: {line(value)}{',' if at < len(types) - 1 else ''}" for at, (key, value) in enumerate(types)]
    out += ["  },", '  "pieces": [']
    for at, piece in enumerate(index["pieces"]):
        out.append("    {")
        out += [f"      {line(key)}: {line(value)}," for key, value in piece.items() if key != "files"]
        out.append('      "files": [')
        files = piece["files"]
        out += [f"        {line(entry)}{',' if n < len(files) - 1 else ''}" for n, entry in enumerate(files)]
        out += ["      ]", "    }" + ("," if at < len(index["pieces"]) - 1 else "")]
    out += ["  ]", "}"]
    return "\n".join(out) + "\n"


def out_of_date(repo: Repo, text: str) -> list[str]:
    path = repo.images / INDEX
    if not path.is_file():
        return [f"{INDEX}: is not there: run build_index.py write"]
    if path.read_text(encoding="utf-8") != text:
        return [f"{INDEX}: is out of date: run build_index.py write"]
    return []


def main(argv: list[str]) -> int:
    if argv not in (["write"], ["check"]):
        print(__doc__.strip())
        return 2
    repo = Repo()
    index, problems, notes = build(repo)
    text = dump(index)
    for note in notes:
        print("note:", note)
    if argv == ["write"]:
        (repo.images / INDEX).write_text(text, encoding="utf-8")
        print(f"wrote images/{INDEX}: {totals(index)}")
    else:
        print(f"the filed art: {totals(index)}")
        problems += out_of_date(repo, text)
    for problem in problems:
        print("problem:", problem)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
