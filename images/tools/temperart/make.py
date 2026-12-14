"""Makes candidates: registers hand-built SVG, runs code-drawn generators, exports SVG.

Every function writes only through paths.Repo.candidate_path, so nothing can land
outside images/temp/<step>/.
"""

from __future__ import annotations

import importlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy
import PIL
from PIL import Image

from .paths import PathError, Repo, run
from .record import new_record, record_path, tool_info, write_record
from .scan import scan_text

MODULE_RE = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
VIEWBOX_RE = re.compile(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)\s*"')
FORBIDDEN_TAGS = {"script", "foreignobject", "image"}


def _tag(el: ET.Element) -> str:
    return el.tag.rsplit("}", 1)[-1].lower()


def check_svg(text: str, label: str) -> None:
    """Refuses SVG that runs code, pulls in outside files or hides private strings."""
    problems = scan_text(text, label)
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise PathError(f"{label}: not valid XML ({err})") from None
    if _tag(root) != "svg":
        raise PathError(f"{label}: the root element is not svg")
    for el in root.iter():
        if _tag(el) in FORBIDDEN_TAGS:
            problems.append(f"{label}: <{_tag(el)}> is not allowed")
        for key, value in el.attrib.items():
            if key.rsplit("}", 1)[-1] == "href" and not value.startswith("#"):
                problems.append(f"{label}: external reference")
    if "viewBox" not in text:
        problems.append(f"{label}: needs a viewBox")
    if problems:
        raise PathError("; ".join(problems))


def svg_size(text: str) -> dict:
    match = VIEWBOX_RE.search(text)
    if not match:
        raise PathError("cannot read the viewBox")
    return {"width": float(match.group(1)), "height": float(match.group(2))}


def renderer_version() -> str:
    out = run(["rsvg-convert", "--version"])
    return out.stdout.splitlines()[0].strip() if out.returncode == 0 and out.stdout else "unavailable"


def register_svg(repo: Repo, path: Path, *, item: str, brief: str) -> Path:
    """Records a hand-built SVG that is already in images/temp/<step>/."""
    svg = repo.resolve_in_temp(path)
    if svg.suffix != ".svg":
        raise PathError("register takes an .svg file")
    if record_path(svg).exists():
        raise PathError("already registered")
    check_svg(svg.read_text(encoding="utf-8"), svg.name)
    record = new_record(
        repo, svg, item=item, method="hand-built-svg",
        tool=tool_info(repo, "hand-built"), seed=None, brief=brief,
        size=svg_size(svg.read_text(encoding="utf-8")),
    )
    write_record(record_path(svg), record)
    return svg


def save_png(image: Image.Image, path: Path) -> None:
    """Deterministic PNG: no metadata, no timestamps, fixed compression."""
    image.save(path, format="PNG", compress_level=6, optimize=False)


def render_script(repo: Repo, module: str, *, step: str, item: str, seed: int,
                  width: int, height: int, name: str, brief: str) -> Path:
    if not MODULE_RE.match(module):
        raise PathError(f"bad generator name: {module!r}")
    mod = importlib.import_module(f"temperart.gen.{module}")
    out = repo.candidate_path(step, name)
    if out.suffix != ".png":
        raise PathError("generators write .png files")
    save_png(mod.draw(seed, width, height), out)
    from .record import sha256

    tool = tool_info(repo, f"temperart.gen.{module}", {
        "script_sha256": sha256(Path(mod.__file__)),
        "python_packages": {"pillow": PIL.__version__, "numpy": numpy.__version__},
    })
    write_record(record_path(out), new_record(
        repo, out, item=item, method="script", tool=tool, seed=seed, brief=brief,
        size={"width": width, "height": height},
    ))
    return out


def render_svg_script(repo: Repo, module: str, *, step: str, item: str, name: str, brief: str,
                      params: dict) -> Path:
    """A generator that returns SVG text (module.svg(**params)); the SVG is then registered."""
    if not MODULE_RE.match(module):
        raise PathError(f"bad generator name: {module!r}")
    mod = importlib.import_module(f"temperart.gen.{module}")
    text = mod.svg(**params)
    check_svg(text, name)
    out = repo.candidate_path(step, name)
    if out.suffix != ".svg":
        raise PathError("this command writes .svg files")
    out.write_text(text, encoding="utf-8")
    from .record import sha256

    record = new_record(
        repo, out, item=item, method="script",
        tool=tool_info(repo, f"temperart.gen.{module}", {"script_sha256": sha256(Path(mod.__file__)), "params": params}),
        seed=None, brief=brief, size=svg_size(text))
    record["third_party"] = list(getattr(mod, "THIRD_PARTY", []))
    write_record(record_path(out), record)
    return out


def symbolic_svg(text: str) -> str:
    """One-colour version: every fill and stroke becomes black.

    Hand-built SVG must set colour with attributes, not style="..." ."""
    if re.search(r'style="[^"]*(fill|stroke)', text):
        raise PathError("use fill/stroke attributes, not style, so the one-colour version is exact")

    def repl(match: re.Match) -> str:
        value = match.group(2).strip().lower()
        if value in ("none", "currentcolor") or value.startswith("url("):
            return match.group(0)
        return f'{match.group(1)}="#000000"'

    text = re.sub(r'<rect width="[\d.]+" height="[\d.]+"(?: rx="[\d.]+")? fill="[^"]*"/>', '', text)  # a full-size background tile would hide everything
    return re.sub(r'\b(fill|stroke)="([^"]*)"', repl, text)


def export_svg(repo: Repo, path: Path, *, item: str, brief: str, sizes: list[int],
               ico_sizes: list[int], symbolic: bool, png_size: tuple[int, int] | None = None) -> list[Path]:
    """PNGs (and optionally an ICO and a one-colour SVG) from a registered SVG."""
    svg = repo.resolve_in_temp(path)
    if svg.suffix != ".svg" or not record_path(svg).exists():
        raise PathError("export takes a registered .svg file")
    text = svg.read_text(encoding="utf-8")
    check_svg(text, svg.name)
    from .record import sha256

    step, stem = svg.parent.name, svg.stem
    source = {"source": svg.name, "source_sha256": sha256(svg), "renderer": renderer_version()}
    made: list[Path] = []

    def finish(out: Path, size: dict, what: str) -> None:
        write_record(record_path(out), new_record(
            repo, out, item=item, method="svg-export",
            tool=tool_info(repo, what, source), seed=None, brief=brief, size=size))
        made.append(out)

    if png_size:
        out = repo.candidate_path(step, f"{stem}.png")
        res = run(["rsvg-convert", "-w", str(png_size[0]), "-h", str(png_size[1]), str(svg), "-o", str(out)])
        if res.returncode != 0:
            out.unlink(missing_ok=True)
            raise PathError(f"rsvg-convert failed: {res.stderr.strip()[:200]}")
        finish(out, {"width": png_size[0], "height": png_size[1]}, "rsvg-convert")
    for n in sizes:
        out = repo.candidate_path(step, f"{stem}-{n}.png")
        res = run(["rsvg-convert", "-w", str(n), "-h", str(n), str(svg), "-o", str(out)])
        if res.returncode != 0:
            out.unlink(missing_ok=True)
            raise PathError(f"rsvg-convert failed: {res.stderr.strip()[:200]}")
        finish(out, {"width": n, "height": n}, "rsvg-convert")
    if ico_sizes:
        big = max(ico_sizes + [256])
        tmp = repo.candidate_path(step, f"_{stem}-ico-source.png", aux=True)
        res = run(["rsvg-convert", "-w", str(big), "-h", str(big), str(svg), "-o", str(tmp)])
        if res.returncode != 0:
            tmp.unlink(missing_ok=True)
            raise PathError("rsvg-convert failed")
        out = repo.candidate_path(step, f"{stem}.ico")
        with Image.open(tmp) as img:
            img.save(out, format="ICO", sizes=[(s, s) for s in ico_sizes])
        tmp.unlink()
        finish(out, {"width": max(ico_sizes), "height": max(ico_sizes)}, "pillow-ico")
    if symbolic:
        out = repo.candidate_path(step, f"{stem}-symbolic.svg")
        out.write_text(symbolic_svg(text), encoding="utf-8")
        check_svg(out.read_text(encoding="utf-8"), out.name)
        finish(out, svg_size(text), "symbolic-svg")
    return made


def contact_sheet(repo: Repo, step: str) -> Path:
    """One PNG that shows every candidate PNG of a step, for review. Not art, no record."""
    from PIL import ImageDraw

    folder = repo.candidate_dir(step, create=False)
    files = sorted(p for p in folder.glob("*.png") if not p.name.startswith("_"))
    if not files:
        raise PathError("no PNG candidates in this step")
    cell, pad = 256, 12
    cols = min(4, len(files))
    rows = -(-len(files) // cols)
    sheet = Image.new("RGB", (cols * (cell + pad) + pad, rows * (cell + pad + 14) + pad), (235, 235, 235))
    draw = ImageDraw.Draw(sheet)
    for i, file in enumerate(files):
        with Image.open(file) as img:
            thumb = img.convert("RGBA")
            thumb.thumbnail((cell, cell))
        x, y = pad + (i % cols) * (cell + pad), pad + (i // cols) * (cell + pad + 14)
        sheet.paste(thumb, (x, y), thumb)
        draw.text((x, y + cell + 1), file.name[:40], fill=(30, 30, 30))
    name = "_contact-sheet.png"
    out = folder / name
    out.unlink(missing_ok=True)
    out = repo.candidate_path(step, name, aux=True)
    sheet.save(out, format="PNG")
    return out
