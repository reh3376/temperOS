"""temperart: the command line. Run it with
    uv run --offline --project images/tools python images/tools/run.py <command>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import check as check_mod
from . import make, review
from .paths import PathError, Repo


def _ints(text: str) -> list[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="temperart", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("register", help="record a hand-built SVG already placed in images/temp/<step>/")
    s.add_argument("path"); s.add_argument("--item", required=True); s.add_argument("--brief", required=True)

    s = sub.add_parser("render", help="run a code-drawn generator into images/temp/<step>/")
    s.add_argument("module"); s.add_argument("--step", required=True); s.add_argument("--item", required=True)
    s.add_argument("--seed", type=int, required=True); s.add_argument("--size", required=True, help="WxH")
    s.add_argument("--name", required=True); s.add_argument("--brief", required=True)

    s = sub.add_parser("export", help="PNG, ICO and one-colour exports of a registered SVG")
    s.add_argument("path"); s.add_argument("--item", required=True); s.add_argument("--brief", required=True)
    s.add_argument("--sizes", default="", help="e.g. 16,24,32"); s.add_argument("--ico", default="", help="e.g. 16,32,48")
    s.add_argument("--symbolic", action="store_true")
    s.add_argument("--png-size", default="", help="WxH, one PNG of the whole SVG")

    s = sub.add_parser("svgsrc", help="run a generator that returns SVG text into images/temp/<step>/")
    s.add_argument("module"); s.add_argument("--step", required=True); s.add_argument("--item", required=True)
    s.add_argument("--name", required=True); s.add_argument("--brief", required=True)
    s.add_argument("--param", action="append", default=[], help="key=value, repeatable")

    s = sub.add_parser("sheet", help="one PNG showing every PNG candidate of a step")
    s.add_argument("step")

    s = sub.add_parser("mark", help="owner said reject or change (not for the image-generator)")
    s.add_argument("paths", nargs="+"); s.add_argument("--state", required=True, choices=["rejected", "superseded"])
    s.add_argument("--note", required=True)

    s = sub.add_parser("approve", help="file approved images (not for the image-generator)")
    s.add_argument("paths", nargs="+"); s.add_argument("--to", required=True, help="e.g. icons/tiers")
    s.add_argument("--note", required=True); s.add_argument("--owner-approved", action="store_true")

    sub.add_parser("check", help="report every broken law; exit 1 if any")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        repo = Repo()
        if args.cmd == "register":
            print(repo.rel(make.register_svg(repo, Path(args.path), item=args.item, brief=args.brief)))
        elif args.cmd == "render":
            width, height = (int(v) for v in args.size.lower().split("x"))
            print(repo.rel(make.render_script(
                repo, args.module, step=args.step, item=args.item, seed=args.seed,
                width=width, height=height, name=args.name, brief=args.brief)))
        elif args.cmd == "svgsrc":
            params = dict(item.split("=", 1) for item in args.param)
            print(repo.rel(make.render_svg_script(repo, args.module, step=args.step, item=args.item,
                                                  name=args.name, brief=args.brief, params=params)))
        elif args.cmd == "export":
            for out in make.export_svg(repo, Path(args.path), item=args.item, brief=args.brief,
                                       sizes=_ints(args.sizes), ico_sizes=_ints(args.ico),
                                       symbolic=args.symbolic,
                                       png_size=tuple(int(v) for v in args.png_size.lower().split("x")) if args.png_size else None):
                print(repo.rel(out))
        elif args.cmd == "sheet":
            print(repo.rel(make.contact_sheet(repo, args.step)))
        elif args.cmd == "mark":
            for path in args.paths:
                review.mark(repo, Path(path), args.state, args.note)
                print(f"{Path(path).name}: {args.state}")
        elif args.cmd == "approve":
            for line in review.approve(repo, [Path(p) for p in args.paths], args.to, args.note,
                                       args.owner_approved):
                print(line)
        elif args.cmd == "check":
            problems, notes = check_mod.check(repo)
            for note in notes:
                print(f"note: {note}")
            for problem in problems:
                print(f"PROBLEM: {problem}")
            print("check: ok" if not problems else f"check: {len(problems)} problem(s)")
            return 1 if problems else 0
    except PathError as err:
        print(f"refused: {err}", file=sys.stderr)
        return 2
    return 0
