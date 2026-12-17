"""Proofs for the laws of the art index (images/tools/build_index.py).

    python3 -I images/tools/tests/test_index.py

Each test of Laws builds a small repository of its own. The one test of ThisRepository reads this
repository: it fails when the filed art breaks a law, or when images/index.json is not the file
the script writes.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import build_index  # noqa: E402
from temperart.paths import Repo  # noqa: E402
from temperart.record import new_record, record_path, write_record  # noqa: E402

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#223344"/></svg>'
MOVING = SVG.replace("/></svg>", '><animate attributeName="width" dur="2s" values="0;64"/></rect></svg>')


def png(width: int, height: int, pixel: bytes, kind: int | None = None) -> bytes:
    """A PNG of one colour. Three bytes make it RGB and four make it RGBA."""
    def chunk(name: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))

    kind = kind if kind is not None else (2 if len(pixel) == 3 else 6)
    rows = b"".join(b"\x00" + pixel * width for _ in range(height))
    head = struct.pack(">IIBBBBB", width, height, 8, kind, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


class Laws(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, capture_output=True)
        (self.root / ".gitignore").write_text("/images/temp/\n/kept-out/\n")
        (self.root / "images").mkdir()
        (self.root / "words.txt").write_text("# a private word list, for the test\nsecretword\n")
        os.environ["TEMPERART_DENY_FILE"] = str(self.root / "words.txt")
        os.environ["TEMPERART_REPO"] = str(self.root)
        self.repo = Repo(self.root)

    def tearDown(self):
        os.environ.pop("TEMPERART_DENY_FILE", None)
        os.environ.pop("TEMPERART_REPO", None)
        self.tmp.cleanup()

    # ---- what a test tree is made of ----------------------------------------
    def art(self, path: str, data, size, source: str | None = None, state: str = "approved") -> Path:
        """One art file with its record. `source` is the filed file it was exported from."""
        full = self.root / "images" / path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_bytes(data if isinstance(data, bytes) else data.encode())
        tool, method = {"name": "test", "commit": "unknown", "tools_dirty": False}, "script"
        if source is not None:
            method = "svg-export"
            made_from = self.root / "images" / source
            tool["source"] = made_from.name
            tool["source_sha256"] = hashlib.sha256(made_from.read_bytes()).hexdigest()
        record = new_record(self.repo, full, item="ART-0.7", method=method, tool=tool, seed=None,
                            brief="A test image.", size={"width": size[0], "height": size[1]}, today="2026-01-01")
        record["review"] = {"state": state, "date": "2026-01-02", "note": ""}
        write_record(record_path(full), record)
        return full

    def pieces(self, *pieces: dict, raw: str | None = None, **top) -> None:
        entry = {"name": "A dot", "type": "icon", "description": "A dot on a square.", "use": "Where a dot is wanted."}
        doc = {"schema": 1, "types": {"icon": "An icon."}, "pieces": [{**entry, **piece} for piece in pieces]}
        doc.update(top)
        (self.root / "images" / "pieces.json").write_text(raw if raw is not None else json.dumps(doc))

    def sound(self) -> None:
        """One piece: an SVG master and a PNG made from it."""
        self.art("icons/dot-dark.svg", SVG, (64, 64))
        self.art("icons/dot-dark-16.png", png(16, 16, b"\x10\x20\x30\x00"), (16, 16), source="icons/dot-dark.svg")
        self.pieces({"dir": "icons", "stem": "dot"})

    def write(self, path: str, text: str) -> None:
        full = self.root / path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(text)

    def built(self) -> tuple[dict, list[str], list[str]]:
        """The index, the problems and the notes of the tree as a commit would hold it.

        The script reads the files that git tracks, so each file of the tree is staged first.
        """
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True, capture_output=True)
        return build_index.build(self.repo)

    def problems(self) -> list[str]:
        return self.built()[1]

    def entry(self, path: str) -> dict:
        index = self.built()[0]
        return next(entry for piece in index["pieces"] for entry in piece["files"] if entry["path"] == path)

    def run_main(self, command: str) -> tuple[int, str]:
        said = io.StringIO()
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True, capture_output=True)
        with contextlib.redirect_stdout(said):
            code = build_index.main([command])
        return code, said.getvalue()

    def assertNamed(self, words: str) -> None:
        problems = self.problems()
        self.assertTrue(any(words in problem for problem in problems), f"{words!r} is not in {problems}")

    # ---- the laws -----------------------------------------------------------
    def test_a_sound_tree_has_no_problem_and_each_fact_is_read(self):
        self.sound()
        index, problems, notes = self.built()
        self.assertEqual((problems, notes), ([], []))
        piece = index["pieces"][0]
        self.assertEqual((piece["id"], piece["themes"], piece["formats"], piece["items"]),
                         ("icons/dot", ["dark"], ["png", "svg"], ["ART-0.7"]))
        self.assertEqual(piece["png_sizes"], ["16x16"])
        self.assertEqual(build_index.totals(index), "1 pieces, 2 files, 0 in use")
        made = self.entry("icons/dot-dark-16.png")
        self.assertEqual(made, {
            "path": "icons/dot-dark-16.png", "format": "png", "theme": "dark", "variant": None, "shape": None,
            "width": 16, "height": 16, "bytes": made["bytes"], "kind": "export", "from": "icons/dot-dark.svg",
            "animated": False, "corner": "#10203000", "in_use": [],
        })
        master = self.entry("icons/dot-dark.svg")
        self.assertEqual((master["kind"], master["from"], master["animated"], master["corner"], master["bytes"]),
                         ("master", None, False, None, len(SVG)))

    def test_the_same_tree_gives_the_same_bytes_and_they_are_json(self):
        self.sound()
        first, second = self.built()[0], self.built()[0]
        self.assertEqual(build_index.dump(first), build_index.dump(second))
        self.assertEqual(json.loads(build_index.dump(first)), first)

    def test_a_file_that_is_no_pieces_is_named(self):
        self.sound()
        self.art("icons/stray.svg", SVG, (64, 64))
        self.art("icons/dot-drak-32.png", png(32, 32, b"\x00\x00\x00"), (32, 32))
        self.art("boot/dot-dark.svg", SVG, (64, 64))
        self.assertNamed("icons/stray.svg: belongs to no piece")
        self.assertNamed("icons/dot-drak-32.png: belongs to no piece")
        self.assertNamed("boot/dot-dark.svg: belongs to no piece")

    def test_a_file_that_two_pieces_claim_is_named(self):
        self.sound()
        self.pieces({"dir": "icons", "stem": "dot"}, {"dir": "icons", "stem": "dot-dark"})
        self.assertNamed("icons/dot-dark.svg: belongs to icons/dot, icons/dot-dark, not to exactly one piece")

    def test_a_piece_that_has_no_file_is_named(self):
        self.sound()
        self.pieces({"dir": "icons", "stem": "dot"}, {"dir": "icons", "stem": "ring"})
        self.assertNamed("pieces.json: icons/ring: has no file")

    def test_a_name_that_disagrees_with_its_record_is_named(self):
        self.sound()
        self.art("icons/dot-dark-32.png", png(16, 16, b"\x00\x00\x00"), (16, 16))
        self.art("icons/dot-dark-16x9.png", png(16, 16, b"\x00\x00\x00"), (16, 16))
        self.art("icons/dot-light-16x9.png", png(32, 18, b"\x00\x00\x00"), (32, 18))
        problems = self.problems()
        self.assertIn("icons/dot-dark-32.png: its name says 32 by 32, and its record says 16 by 16", problems)
        self.assertIn("icons/dot-dark-16x9.png: its name says 16x9, and its record says 16 by 16", problems)
        self.assertEqual([p for p in problems if "dot-light" in p], [])
        self.assertEqual(self.entry("icons/dot-light-16x9.png")["shape"], "16x9")

    def test_a_png_that_is_not_the_size_its_record_says_is_named(self):
        self.sound()
        self.art("icons/dot-light-32.png", png(16, 16, b"\x00\x00\x00"), (32, 32))
        self.assertNamed("icons/dot-light-32.png: is 16 by 16, and its record says 32 by 32")

    def test_an_export_whose_master_is_not_filed_is_named(self):
        self.sound()
        self.art("icons/dot-dark.svg", MOVING, (64, 64))
        self.assertNamed("icons/dot-dark-16.png: is an export of a file that is not filed with its piece")
        self.assertIsNone(self.entry("icons/dot-dark-16.png")["from"])

    def test_a_file_changed_after_its_approval_is_named(self):
        self.sound()
        (self.root / "images/icons/dot-dark-16.png").write_bytes(png(16, 16, b"\xff\xff\xff\xff"))
        self.assertNamed("icons/dot-dark-16.png: does not match its record")

    def test_a_file_with_no_record_or_one_not_approved_is_named(self):
        self.sound()
        self.write("images/icons/dot-light.svg", SVG)
        self.art("icons/dot-light-16.png", png(16, 16, b"\x00\x00\x00"), (16, 16), state="pending")
        self.assertNamed("icons/dot-light.svg: has no record")
        self.assertNamed("icons/dot-light-16.png: is in a folder for approved art, and its record says pending")

    def test_a_record_without_its_image_is_named(self):
        self.sound()
        (self.root / "images/icons/dot-dark-16.png").unlink()
        self.assertNamed("icons/dot-dark-16.png.json: is a record without its image")

    def test_a_file_is_in_use_when_a_file_outside_the_art_folder_names_it(self):
        self.sound()
        self.write("build/splash.conf", "Splash=images/icons/dot-dark-16.png\n")
        self.write("docs/a.md", "The icon is at ../images/icons/dot-dark-16.png.\n")
        self.write("images/notes.md", "See images/icons/dot-dark.svg here.\n")
        self.write("docs/b.md", "A copy is kept at site/images/icons/dot-dark.svg and its record is images/icons/dot-dark.svg.json\n")
        self.write("kept-out/c.md", "images/icons/dot-dark.svg\n")
        index = self.built()[0]
        self.assertEqual(self.entry("icons/dot-dark-16.png")["in_use"], ["build/splash.conf", "docs/a.md"])
        self.assertEqual(self.entry("icons/dot-dark.svg")["in_use"], [])
        self.assertEqual(index["pieces"][0]["in_use"], ["build/splash.conf", "docs/a.md"])
        self.assertEqual(build_index.totals(index), "1 pieces, 2 files, 1 in use")

    def test_a_variable_before_the_folder_is_a_use_and_another_folder_is_not(self):
        self.sound()
        self.write("build/a.sh", 'cp "$ROOT/images/icons/dot-dark-16.png" "$DEST"\n')
        self.write("build/b.sh", 'cp "${ROOT}/images/icons/dot-dark-16.png" "$DEST"\n')
        self.write("build/c.sh", 'cp "$ROOT"/images/icons/dot-dark-16.png "$DEST"\n')
        self.write("build/d.sh", 'cp "$ROOT/site/images/icons/dot-dark-16.png" "$DEST"\n')
        self.write("build/e.sh", 'cp myimages/icons/dot-dark-16.png "$DEST"\n')
        self.assertEqual(self.entry("icons/dot-dark-16.png")["in_use"], ["build/a.sh", "build/b.sh", "build/c.sh"])

    def test_a_file_that_git_does_not_track_is_not_read(self):
        self.sound()
        self.built()
        self.write("scratch/notes.txt", "images/icons/dot-dark-16.png\n")
        self.art("icons/stray.svg", SVG, (64, 64))
        index, problems, _ = build_index.build(self.repo)
        self.assertEqual(problems, [])
        self.assertNotIn("scratch", build_index.dump(index))
        self.assertEqual(self.entry("icons/dot-dark-16.png")["in_use"], ["scratch/notes.txt"])
        self.assertNamed("icons/stray.svg: belongs to no piece")

    def test_a_folder_or_a_file_that_is_not_filed_puts_nothing_in_use_and_gets_a_note(self):
        self.sound()
        self.write("build/copy.conf", "Tree=images/icons/\nOne=images/icons/gone-dark-16.png\nTool=images/tools/run.py\n")
        index, problems, notes = self.built()
        self.assertEqual(problems, [])
        self.assertEqual(notes, ["build/copy.conf: names the folder images/icons: a folder puts no file in use",
                                 "build/copy.conf: names images/icons/gone-dark-16.png, which is not a filed file"])
        self.assertEqual(index["pieces"][0]["in_use"], [])

    def test_two_changes_made_apart_merge_to_the_index_of_both(self):
        """Why the index holds no total: git merges two totals that each rose by one into a wrong one."""
        self.sound()
        self.art("icons/ring-dark.svg", SVG.replace("223344", "445566"), (64, 64))
        self.pieces({"dir": "icons", "stem": "dot"}, {"dir": "icons", "stem": "ring"})
        uses = {"a": "Art=images/icons/dot-dark-16.png\n", "b": "Art=images/icons/ring-dark.svg\n"}
        with tempfile.TemporaryDirectory() as aside:
            for name, there in (("base", ""), ("ours", "a"), ("theirs", "b"), ("both", "ab")):
                for letter, text in uses.items():
                    (self.root / f"build-{letter}.conf").unlink(missing_ok=True)
                    if letter in there:
                        self.write(f"build-{letter}.conf", text)
                (Path(aside) / name).write_text(build_index.dump(self.built()[0]))
            merged = subprocess.run(["git", "merge-file", "-p", "ours", "base", "theirs"],
                                    cwd=aside, capture_output=True, text=True)
            self.assertEqual((merged.returncode, merged.stdout), (0, (Path(aside) / "both").read_text()))

    def test_an_index_that_is_behind_or_missing_fails_the_check(self):
        self.sound()
        code, said = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("index.json: is not there", said)
        self.assertEqual(self.run_main("write"), (0, "wrote images/index.json: 1 pieces, 2 files, 0 in use\n0 problem(s)\n"))
        self.assertEqual(self.run_main("check"), (0, "the filed art: 1 pieces, 2 files, 0 in use\n0 problem(s)\n"))
        self.write("build/splash.conf", "Splash=images/icons/dot-dark-16.png\n")
        code, said = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("index.json: is out of date", said)
        self.assertEqual(self.run_main("write")[0], 0)
        self.assertEqual(self.run_main("check")[0], 0)

    def test_a_broken_law_fails_the_check_and_the_write(self):
        self.sound()
        self.art("icons/stray.svg", SVG, (64, 64))
        self.assertEqual(self.run_main("write")[0], 1)
        code, said = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("icons/stray.svg: belongs to no piece", said)

    def test_a_moving_svg_is_read_and_a_png_of_another_kind_is_refused(self):
        self.sound()
        self.art("icons/dot-light.svg", MOVING, (64, 64))
        self.art("icons/dot-light-16.png", png(16, 16, b"\x0a\x0b\x0c"), (16, 16))
        self.assertEqual(self.problems(), [])
        self.assertTrue(self.entry("icons/dot-light.svg")["animated"])
        self.assertEqual(self.entry("icons/dot-light-16.png")["corner"], "#0a0b0cff")
        self.art("icons/dot-light-32.png", png(32, 32, b"\x01", kind=3), (32, 32))
        self.assertNamed("icons/dot-light-32.png: its first pixel cannot be read")

    def test_what_is_wrong_with_the_list_is_named(self):
        self.sound()
        for piece, words in (
            ({"dir": "icons", "stem": "dot", "description": " "}, "icons/dot: missing, empty or unknown: description"),
            ({"dir": "icons", "stem": "dot", "in_use": "yes"}, "icons/dot: missing, empty or unknown: in_use"),
            ({"dir": "icons", "stem": "dot", "note": ""}, "icons/dot: missing, empty or unknown: note"),
            ({"dir": "icons", "stem": "dot", "type": "glyph"}, "icons/dot: unknown type glyph"),
            ({"dir": "tools", "stem": "dot"}, "tools/dot: is not in a folder for approved art"),
        ):
            self.pieces(piece)
            self.assertNamed(words)
        self.pieces({"dir": "icons", "stem": "dot"}, {"dir": "icons", "stem": "dot"})
        self.assertNamed("icons/dot: is listed twice")
        self.pieces({"dir": "icons", "stem": "dot"}, schema=2)
        self.assertNamed("pieces.json: unknown schema")
        self.pieces(raw="{")
        self.assertNamed("pieces.json: cannot be read")
        (self.root / "images/pieces.json").unlink()
        self.assertNamed("pieces.json: cannot be read")

    def test_a_private_word_or_a_path_of_this_machine_in_the_list_is_named(self):
        self.sound()
        self.pieces({"dir": "icons", "stem": "dot", "note": "Drawn for Secretword."})
        problems = self.problems()
        self.assertIn("pieces.json: contains a word from the deny list", problems)
        self.assertIn("index.json: contains a word from the deny list", problems)
        self.pieces({"dir": "icons", "stem": "dot"}, about="Kept for Secretword.")
        self.assertEqual(self.problems(), ["pieces.json: contains a word from the deny list"])
        self.pieces({"dir": "icons", "stem": "dot", "use": "Copied to /Users/someone/art."})
        self.assertNamed("pieces.json: contains a absolute path")

    def test_a_document_belongs_to_a_piece_and_needs_no_record(self):
        self.sound()
        self.write("images/brand/palette.json", "{}\n")
        self.pieces({"dir": "icons", "stem": "dot"}, {"dir": "brand", "stem": "palette"})
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.entry("brand/palette.json")["kind"], "document")
        self.write("images/brand/palette-dark.json", "{}\n")
        self.assertNamed("brand/palette-dark.json: is not an image, and its name says more than its piece's")


class ThisRepository(unittest.TestCase):
    def test_the_filed_art_keeps_every_law_and_the_index_is_current(self):
        repo = Repo(Path(__file__).resolve().parents[3])
        index, problems, _ = build_index.build(repo)
        self.assertEqual(problems + build_index.out_of_date(repo, build_index.dump(index)), [])


if __name__ == "__main__":
    unittest.main()
