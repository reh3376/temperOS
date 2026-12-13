"""Step 4 login and lock backgrounds (ART-4.2): a soft radial field with the mark centred.

svg(mode, width, height). No fine texture, so it survives the desktop's blur.
"""

from __future__ import annotations

from . import marks

THIRD_PARTY: list = []


def svg(mode: str = "dark", width: str = "3840", height: str = "2160") -> str:
    w, h = int(width), int(height)
    if mode == "dark":
        inner, outer, c = "#2b333b", "#14181c", marks.MODES["dark"]
    else:
        inner, outer, c = "#f1f3f5", "#c3ccd2", marks.MODES["light"]
    size = min(w, h) * 0.13
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs><radialGradient id="r" cx="0.5" cy="0.45" r="0.75"><stop offset="0" stop-color="{inner}"/>'
            f'<stop offset="1" stop-color="{outer}"/></radialGradient></defs><rect width="{w}" height="{h}" fill="url(#r)"/>'
            f'<g transform="translate({(w - size) / 2:.2f} {h * 0.30:.2f}) scale({size / 64:.4f})">{marks._shapes(4, c["main"], c["accent"])}</g></svg>')
