"""Step 3 boot splash (ART-3.1): the mark centred on a flat field, built to fit any screen shape.

svg(width, height): the mark is 22% of the short side, centred, on the direction A background.
"""

from __future__ import annotations

from . import marks

THIRD_PARTY: list = []


def svg(width: str = "1920", height: str = "1080") -> str:
    w, h = int(width), int(height)
    size = min(w, h) * 0.22
    c = marks.MODES["dark"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{c["tile"]}"/>'
            f'<g transform="translate({(w - size) / 2:.2f} {(h - size) / 2:.2f}) scale({size / 64:.4f})">{marks._shapes(4, c["main"], c["accent"])}</g></svg>')
