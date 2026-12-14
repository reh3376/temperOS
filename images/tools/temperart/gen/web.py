"""Step 7 web art (ART-7.1 to 7.3): favicon, touch icon, social card and repository banner.

svg(kind, name, tagline): kind is favicon | touch | social | banner. Cards carry the lockup only, in the drawn lettering of letters.py; the tagline was dropped on 2026-12-13.
"""

from __future__ import annotations

from . import letters, marks, wordmark

THIRD_PARTY: list = []


def _mark(x: float, y: float, size: float, rx: float = 8) -> str:
    c = marks.MODES["dark"]
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 64:.4f})"><rect width="64" height="64" rx="{rx}" fill="{c["tile"]}"/>'
            f'{marks._shapes(4, c["main"], c["accent"])}</g>')


def _card(w: int, h: int, name: str, unit: float) -> str:
    """The horizontal lockup on the dark field, centred. No tagline: the drawn lettering is only the name."""
    c = marks.MODES["dark"]
    cap = unit * 0.50
    g, ww, _ = letters.text(name, cap, c["ink"])
    gap = unit * 0.36
    x0 = (w - (unit + gap + ww)) / 2
    ymid = h / 2 - h * 0.01
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{c["tile"]}"/>'
            f'<rect x="0" y="{h - h * 0.012:.1f}" width="{w}" height="{h * 0.012:.1f}" fill="{c["accent"]}"/>'
            f'{_mark(x0, ymid - unit / 2, unit)}<g transform="translate({x0 + unit + gap:.2f} {ymid + cap / 2:.2f})">{g}</g></svg>')


def svg(kind: str = "favicon", name: str = "temperOS", tagline: str = "Reliable, temporally correct data on every tier of a plant.") -> str:
    if kind == "favicon":
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{_mark(0, 0, 64)[:-4]}</g></svg>' if False else \
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{_mark(0, 0, 64)}</svg>'
    if kind == "touch":
        c = marks.MODES["dark"]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><rect width="64" height="64" fill="{c["tile"]}"/>'
                f'<g transform="translate(6.4 6.4) scale(0.8)">{marks._shapes(4, c["main"], c["accent"])}</g></svg>')
    if kind == "social":
        return _card(1200, 630, name, 190)
    return _card(1280, 640, name, 200)
