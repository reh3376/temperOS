"""Step 7 web art (ART-7.1 to 7.3): favicon, touch icon, social card and repository banner.

svg(kind, name, tagline): kind is favicon | touch | social | banner. Text is set from Inter as outlines (see wordmark.py).
"""

from __future__ import annotations

from . import marks, wordmark

THIRD_PARTY = wordmark.THIRD_PARTY


def _mark(x: float, y: float, size: float, rx: float = 8) -> str:
    c = marks.MODES["dark"]
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 64:.4f})"><rect width="64" height="64" rx="{rx}" fill="{c["tile"]}"/>'
            f'{marks._shapes(4, c["main"], c["accent"])}</g>')


def _text(text: str, x: float, y: float, size: float, fill: str) -> str:
    d, _, _, _ = wordmark.outlines(text, size)
    return f'<path transform="translate({x:.2f} {y:.2f})" d="{d}" fill="{fill}"/>'


def _card(w: int, h: int, name: str, tagline: str, unit: float, word: float, tag: float) -> str:
    c = marks.MODES["dark"]
    x0 = w * 0.09
    ymid = h / 2
    _, ww, cap, _ = wordmark.outlines(name, word)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{c["tile"]}"/>'
            f'<rect x="0" y="{h - h * 0.012:.1f}" width="{w}" height="{h * 0.012:.1f}" fill="{c["accent"]}"/>'
            f'{_mark(x0, ymid - unit / 2 - h * 0.04, unit)}'
            f'{_text(name, x0 + unit + w * 0.04, ymid - h * 0.04 + cap / 2 - h * 0.02, word, c["ink"])}'
            f'{_text(tagline, x0, ymid + unit / 2 + h * 0.10, tag, c["mute"])}</svg>')


def svg(kind: str = "favicon", name: str = "temperOS", tagline: str = "Reliable, temporally correct data on every tier of a plant.") -> str:
    if kind == "favicon":
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{_mark(0, 0, 64)[:-4]}</g></svg>' if False else \
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{_mark(0, 0, 64)}</svg>'
    if kind == "touch":
        c = marks.MODES["dark"]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"><rect width="64" height="64" fill="{c["tile"]}"/>'
                f'<g transform="translate(6.4 6.4) scale(0.8)">{marks._shapes(4, c["main"], c["accent"])}</g></svg>')
    if kind == "social":
        return _card(1200, 630, name, tagline, 190, 120, 34)
    return _card(1280, 640, name, tagline, 200, 128, 36)
