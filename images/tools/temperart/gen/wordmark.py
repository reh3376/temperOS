"""Step 2 wordmark and lockups (ART-2.2, ART-2.3), set in Inter SemiBold and converted to outlines.

svg(kind, name, mode): kind is word | horizontal | stacked | sheet. The rename kit is this file:
pass another name and the same wordmark and lockups come out. Advance widths only, no kerning.
"""

from __future__ import annotations

from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from . import marks

FONT = Path(__file__).resolve().parents[2] / "fonts" / "inter" / "Inter-SemiBold.otf"
THIRD_PARTY = [{
    "what": "Inter 4.1, SemiBold, by The Inter Project Authors, set as outlines (github.com/rsms/inter, release v4.1)",
    "licence": "SIL Open Font License 1.1, copy kept in images/tools/fonts/inter/LICENSE.txt",
}]
TRACK = 0.01  # extra space per letter, in em


def outlines(text: str, size: float) -> tuple[str, float, float, float]:
    """Return (path data, width, cap height, descender) with the baseline at y = 0, y up is negative."""
    font = TTFont(str(FONT))
    gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    upm = font["head"].unitsPerEm
    k = size / upm
    pen = SVGPathPen(gs)
    x = 0.0
    for ch in text:
        name = cmap[ord(ch)]
        gs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += hmtx[name][0] * k + TRACK * size
    cap = font["OS/2"].sCapHeight * k
    return pen.getCommands(), x - TRACK * size, cap, 0.2 * size


def _word(name: str, mode: str, x: float, y: float, size: float) -> tuple[str, float, float]:
    d, w, cap, _ = outlines(name, size)
    return f'<path transform="translate({x:.2f} {y:.2f})" d="{d}" fill="{marks.MODES[mode]["main"]}"/>', w, cap


def _doc(w: float, h: float, body: str, bg: str | None = None) -> str:
    back = f'<rect width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}">'
            f'{back}{body}</svg>')


def _mark(mode: str, x: float, y: float, size: float) -> str:
    c = marks.MODES[mode]
    tile = "" if mode == "mono" else f'<rect width="64" height="64" rx="8" fill="{c["tile"]}"/>'
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 64:.4f})">'
            f'{tile}{marks._shapes(4, c["main"], c["accent"])}</g>')


def horizontal(name: str, mode: str, unit: float = 100.0) -> str:
    """Mark of height `unit`, gap of unit/2, wordmark with cap height 0.45 of the mark; clear space = unit/2."""
    size = unit * 0.62
    d, w, cap, _ = outlines(name, size)
    pad = unit / 2
    word, _, _ = _word(name, mode, pad + unit + unit / 2, pad + unit / 2 + cap / 2, size)
    return _doc(pad * 2 + unit * 1.5 + w, pad * 2 + unit, _mark(mode, pad, pad, unit) + word)


def stacked(name: str, mode: str, unit: float = 100.0) -> str:
    size = unit * 0.62
    d, w, cap, _ = outlines(name, size)
    pad = unit / 2
    width = pad * 2 + max(w, unit)
    word, _, _ = _word(name, mode, (width - w) / 2, pad + unit + unit / 5 + cap, size)
    return _doc(width, pad * 2 + unit + unit / 5 + cap, _mark(mode, (width - unit) / 2, pad, unit) + word)


def word(name: str, mode: str) -> str:
    size = 100.0
    d, w, cap, desc = outlines(name, size)
    body, _, _ = _word(name, mode, 20, 20 + cap, size)
    return _doc(w + 40, cap + 40 + desc * 0.0, body)


def sheet(name: str) -> str:
    W, H = 3840, 2160
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="230" font-family="sans-serif" font-size="110" font-weight="600" fill="#1f2830">Wordmark and lockups</text>',
         '<text x="160" y="305" font-family="sans-serif" font-size="44" fill="#5d6c77">Inter SemiBold as outlines. Dark uses direction A, light uses direction C. Clear space is half the mark height on every side.</text>']
    y = 400
    for mode, bg in (("dark", "#20262c"), ("light", "#e3e7ea")):
        x = 160
        for kind, scale in (("horizontal", 2.6), ("stacked", 2.6)):
            doc = horizontal(name, mode) if kind == "horizontal" else stacked(name, mode)
            import re
            m = re.match(r'<svg[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', doc)
            w, h = float(m.group(1)), float(m.group(2))
            inner = doc[doc.index(">") + 1: -6]
            p.append(f'<g transform="translate({x} {y}) scale({scale})"><rect width="{w}" height="{h}" rx="14" fill="{bg}"/>{inner}</g>')
            x += w * scale + 80
        y += 900
    p.append("</svg>")
    return "\n".join(p)


def svg(kind: str = "sheet", name: str = "temperOS", mode: str = "dark") -> str:
    return {"sheet": lambda: sheet(name), "horizontal": lambda: horizontal(name, mode),
            "stacked": lambda: stacked(name, mode), "word": lambda: word(name, mode)}[kind]()
