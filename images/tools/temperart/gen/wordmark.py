"""Step 2 wordmark and lockups (ART-2.2, ART-2.3), set in the drawn monoline lettering of letters.py.

svg(kind, name, mode): kind is word | horizontal | stacked | sheet. The lettering was redrawn on 2026-12-13 after the owner
rejected the first set (a stock sans). Only the letters in letters.py exist, so another name needs its letters drawn first.
"""

from __future__ import annotations

from . import letters, marks

THIRD_PARTY: list = []

DESC = 34 + letters.H     # descender of p, in letter units


def _word(name: str, mode: str, x: float, y: float, cap: float) -> tuple[str, float]:
    g, w, _ = letters.text(name, cap, marks.MODES[mode]["main"])
    return f'<g transform="translate({x:.2f} {y:.2f})">{g}</g>', w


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
    """Mark of height `unit`; the wordmark's cap height is 0.50 of it, centred on the mark; gap 0.36 unit; clear space unit/2."""
    cap = unit * 0.50
    pad = unit / 2
    _, w, _ = letters.text(name, cap, "#000")
    word, _ = _word(name, mode, pad + unit + unit * 0.36, pad + unit / 2 + cap / 2, cap)
    return _doc(pad * 2 + unit * 1.36 + w, pad * 2 + unit, _mark(mode, pad, pad, unit) + word)


def stacked(name: str, mode: str, unit: float = 100.0) -> str:
    """Mark above the name; the wordmark's cap height is 0.34 of the mark, gap 0.26 unit."""
    cap = unit * 0.34
    pad = unit / 2
    _, w, _ = letters.text(name, cap, "#000")
    width = pad * 2 + max(w, unit)
    top = pad + unit + unit * 0.26
    word, _ = _word(name, mode, (width - w) / 2, top + cap, cap)
    return _doc(width, top + cap + DESC * cap / letters.CAP + pad * 0.8, _mark(mode, (width - unit) / 2, pad, unit) + word)


def word(name: str, mode: str) -> str:
    cap = 100.0
    g, w, _ = letters.text(name, cap, marks.MODES[mode]["main"])
    pad = 30
    return _doc(w + 2 * pad, cap + DESC + 2 * pad, f'<g transform="translate({pad} {pad + cap})">{g}</g>')


def sheet(name: str) -> str:
    W, H = 3840, 2160
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="230" font-family="sans-serif" font-size="110" font-weight="600" fill="#1f2830">Wordmark and lockups</text>',
         '<text x="160" y="305" font-family="sans-serif" font-size="44" fill="#5d6c77">Drawn monoline lettering. Dark uses direction A, light uses direction C. Clear space is half the mark height on every side.</text>']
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
