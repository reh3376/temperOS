"""Step 5 kiosk screens (ART-5.1, ART-5.2): idle and waiting, no text, no motion.

svg(kind, mode, width, height). idle: a very quiet field with a faint mark. waiting: the same with a still rail under the mark.
Both stay low in luminance so they do not glare in a plant at night.
"""

from __future__ import annotations

from . import marks

THIRD_PARTY: list = []


def svg(kind: str = "idle", mode: str = "dark", width: str = "3840", height: str = "2160") -> str:
    w, h = int(width), int(height)
    if mode == "dark":
        inner, outer, c, op = "#1d2329", "#0f1215", marks.MODES["dark"], 0.38
    else:
        inner, outer, c, op = "#c6cdd2", "#aeb7be", marks.MODES["light"], 0.5
    size = min(w, h) * (0.10 if kind == "idle" else 0.12)
    x, y = (w - size) / 2, (h - size) / 2 - (h * 0.03 if kind == "waiting" else 0)
    body = (f'<g opacity="{op}" transform="translate({x:.2f} {y:.2f}) scale({size / 64:.4f})">{marks._shapes(4, c["main"], c["accent"])}</g>')
    if kind == "waiting":
        rw = size * 1.6
        body += (f'<rect x="{(w - rw) / 2:.2f}" y="{y + size + h * 0.05:.2f}" width="{rw:.2f}" height="{max(4, h * 0.004):.2f}" rx="2" '
                 f'fill="{c["main"]}" opacity="{op * 0.6:.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs><radialGradient id="r" cx="0.5" cy="0.5" r="0.8"><stop offset="0" stop-color="{inner}"/>'
            f'<stop offset="1" stop-color="{outer}"/></radialGradient></defs><rect width="{w}" height="{h}" fill="url(#r)"/>{body}</svg>')
