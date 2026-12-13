"""Proofs for the laws of images/tools. Each test runs against a throwaway git repo."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from temperart import make, review
from temperart.check import check
from temperart.paths import PathError, Repo
from temperart.record import read_record, record_path, write_record

SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect x="8" y="8" width="48" height="48" rx="8" fill="#223344" stroke="#ccddee" stroke-width="4"/>'
    "</svg>"
)


def sh(root: Path, *cmd: str) -> None:
    subprocess.run(cmd, cwd=root, check=True, capture_output=True)


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        sh(self.root, "git", "init", "-q")
        (self.root / ".gitignore").write_text("/images/temp/\n")
        (self.root / "images").mkdir()
        self.repo = Repo(self.root)
        deny = self.root / "deny.txt"
        deny.write_text("# test list\nsecretword\n")
        os.environ["TEMPERART_DENY_FILE"] = str(deny)

    def tearDown(self):
        os.environ.pop("TEMPERART_DENY_FILE", None)
        self.tmp.cleanup()

    def svg(self, name="glyph.svg", step="step-x") -> Path:
        folder = self.repo.candidate_dir(step)
        path = folder / name
        path.write_text(SVG)
        return path

    def candidate(self, name="field.png", seed=7):
        return make.render_script(self.repo, "step0_field", step="step-x", item="ART-0.7",
                                  seed=seed, width=64, height=36, name=name, brief="A test field.")


class Laws(Fixture):
    def test_law3_same_inputs_same_bytes(self):
        a = self.candidate("a.png", 7)
        b = self.candidate("b.png", 7)
        c = self.candidate("c.png", 8)
        digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
        self.assertEqual(digest(a), digest(b))
        self.assertNotEqual(digest(a), digest(c))

    def test_law2_temp_must_be_ignored(self):
        (self.root / ".gitignore").write_text("")
        with self.assertRaises(PathError):
            self.repo.candidate_dir("step-x")

    def test_law7_writes_stay_in_temp(self):
        for bad in ("../x", "a/b", "/abs", ".hidden", "UP"):
            with self.assertRaises(PathError):
                self.repo.candidate_path("step-x", bad)
        with self.assertRaises(PathError):
            self.repo.candidate_dir("../up")
        outside = self.root / "outside.png"
        outside.write_bytes(b"x")
        with self.assertRaises(PathError):
            self.repo.resolve_in_temp(outside)
        link = self.repo.candidate_dir("step-x") / "link.png"
        link.symlink_to(outside)
        with self.assertRaises(PathError):
            self.repo.resolve_in_temp(link)
        with self.assertRaises(PathError):
            self.repo.permanent_dir("../escape")
        with self.assertRaises(PathError):
            self.repo.permanent_dir("temp/x")

    def test_law5_private_strings_refused(self):
        path = self.svg()
        with self.assertRaises(PathError):
            make.register_svg(self.repo, path, item="ART-0.7", brief="made at /Users/someone/work")
        with self.assertRaises(PathError):
            make.register_svg(self.repo, path, item="ART-0.7", brief="for secretword only")
        path.write_text(SVG.replace("<rect", "<!-- secretword --><rect"))
        with self.assertRaises(PathError):
            make.register_svg(self.repo, path, item="ART-0.7", brief="A glyph.")

    def test_svg_that_runs_code_or_loads_files_is_refused(self):
        for evil in ('<script>1</script>', '<image href="http://x/y.png"/>', '<use href="http://x/y.svg#a"/>'):
            path = self.repo.candidate_dir("step-x") / "evil.svg"
            path.write_text(SVG.replace("</svg>", evil + "</svg>"))
            with self.assertRaises(PathError):
                make.register_svg(self.repo, path, item="ART-0.7", brief="A glyph.")
            path.unlink()

    def test_law4_record_matches_and_tamper_is_caught(self):
        out = self.candidate()
        rec = read_record(record_path(out))
        self.assertEqual(rec["review"]["state"], "pending")
        out.write_bytes(out.read_bytes() + b"x")
        with self.assertRaises(PathError):
            review.approve(self.repo, [out], "icons/test", "ok", True)

    def test_law1_and_law6_approval(self):
        out = self.candidate()
        with self.assertRaises(PathError):
            review.approve(self.repo, [out], "icons/test", "ok", False)   # needs the owner flag
        with self.assertRaises(PathError):
            review.approve(self.repo, [out], "nowhere/test", "ok", True)  # unknown folder
        self.assertEqual(review.approve(self.repo, [out], "icons/test", "ok", True),
                         [f"{out.name}: approved"])
        self.assertFalse(out.exists() or record_path(out).exists())
        placed = self.repo.images / "icons/test" / out.name
        self.assertTrue(placed.exists())
        self.assertEqual(read_record(record_path(placed))["review"]["state"], "approved")
        problems, _ = check(self.repo)
        self.assertEqual(problems, [])
        placed.write_bytes(placed.read_bytes() + b"x")
        problems, _ = check(self.repo)
        self.assertTrue(any("does not match" in p for p in problems))

    def test_law6_a_rejected_image_cannot_be_approved(self):
        out = self.candidate()
        review.mark(self.repo, out, "rejected", "not right")
        with self.assertRaises(PathError):
            review.approve(self.repo, [out], "icons/test", "ok", True)

    def test_law6_crash_halfway_is_finished_by_a_rerun(self):
        out = self.candidate()
        dest = self.repo.permanent_dir("icons/test")
        dest.mkdir(parents=True)
        # Simulate a crash after the copy and the approved record, before the originals were removed.
        rec = read_record(record_path(out))
        (dest / out.name).write_bytes(out.read_bytes())
        rec["review"] = {"state": "approved", "date": "2026-01-01", "note": "ok"}
        write_record(record_path(dest / out.name), rec)
        self.assertTrue(out.exists())
        self.assertEqual(review.approve(self.repo, [out], "icons/test", "ok", True),
                         [f"{out.name}: already approved"])
        self.assertFalse(out.exists() or record_path(out).exists())
        self.assertEqual(review.approve(self.repo, [out], "icons/test", "ok", True),
                         [f"{out.name}: already approved"])
        self.assertEqual(check(self.repo)[0], [])

    def test_check_reports_problems(self):
        out = self.candidate()
        shadow = self.repo.images / "web"
        shadow.mkdir()
        (shadow / "loose.png").write_bytes(out.read_bytes())   # no record
        (self.repo.images / "stray.png").write_bytes(b"x")      # outside the folders
        problems, _ = check(self.repo)
        self.assertTrue(any("loose.png: no record" in p for p in problems))
        self.assertTrue(any("stray.png" in p for p in problems))
        rec = json.loads(record_path(out).read_text())
        rec["brief"] = "contains secretword"
        record_path(out).write_text(json.dumps(rec))
        problems, _ = check(self.repo)
        self.assertTrue(any("deny list" in p for p in problems))

    def test_check_flags_tracked_temp_files(self):
        out = self.candidate()
        sh(self.root, "git", "add", "-f", str(out))
        problems, _ = check(self.repo)
        self.assertTrue(any("tracked by git" in p for p in problems))


class Exports(Fixture):
    def test_export_makes_png_ico_and_symbolic_with_records(self):
        path = self.svg()
        make.register_svg(self.repo, path, item="ART-0.7", brief="A plain test glyph.")
        made = make.export_svg(self.repo, path, item="ART-0.7", brief="A plain test glyph.",
                               sizes=[16, 32], ico_sizes=[16, 32], symbolic=True)
        names = sorted(p.name for p in made)
        self.assertEqual(names, ["glyph-16.png", "glyph-32.png", "glyph-symbolic.svg", "glyph.ico"])
        for p in made:
            self.assertEqual(read_record(record_path(p))["review"]["state"], "pending")
        text = (path.parent / "glyph-symbolic.svg").read_text()
        self.assertNotIn("#223344", text)
        self.assertIn('fill="#000000"', text)
        self.assertEqual(check(self.repo)[0], [])

    def test_contact_sheet(self):
        self.candidate("a.png", 1)
        self.candidate("b.png", 2)
        sheet = make.contact_sheet(self.repo, "step-x")
        self.assertTrue(sheet.exists())
        self.assertEqual(check(self.repo)[0], [])


if __name__ == "__main__":
    unittest.main()
