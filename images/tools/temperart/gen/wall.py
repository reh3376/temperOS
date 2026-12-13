"""Step 4 wallpapers (ART-4.1) in three designs, each in dark and light: steel, strata, traces.

svg(kind, mode, width, height). Colours come from images/brand/palette.json (directions A and C).
Quiet on purpose: desktop icons and windows sit on top of these.
"""

from __future__ import annotations

import math

THIRD_PARTY: list = []

DARK = dict(bg0="#2b333b", bg1="#171b20", ink="#dde2e7", accent="#e2c58c", mid="#39424b")
LIGHT = dict(bg0="#eef0f2", bg1="#cdd4d9", ink="#2d3842", accent="#a8895f", mid="#b9c4cb")


def _head(w: int, h: int) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'


def steel(mode: str, w: int, h: int) -> str:
    c = DARK if mode == "dark" else LIGHT
    ink_a = 0.5 if mode == "dark" else 0.35
    streak = "1 1 1" if mode == "dark" else "0 0 0"
    r, g, b = streak.split()
    line = ('<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#e8d19e"/><stop offset=".35" stop-color="#c0894d"/>'
            '<stop offset=".7" stop-color="#7b5d8e"/><stop offset="1" stop-color="#4f7fb5"/></linearGradient>') if mode == "dark" else \
           ('<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#a8895f"/><stop offset="1" stop-color="#6b5a45"/></linearGradient>')
    return (_head(w, h) + f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["bg0"]}"/>'
            f'<stop offset="1" stop-color="{c["bg1"]}"/></linearGradient>{line}'
            f'<filter id="f" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.0006 0.8" numOctaves="2" seed="4"/>'
            f'<feColorMatrix type="matrix" values="0 0 0 0 {r}  0 0 0 0 {g}  0 0 0 0 {b}  {ink_a} 0 0 0 -0.14"/></filter></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#g)"/><rect width="{w}" height="{h}" fill="#000" filter="url(#f)"/>'
            f'<rect y="{h * 0.74:.1f}" width="{w}" height="{max(6, h * 0.006):.1f}" fill="url(#t)"/></svg>')


def strata(mode: str, w: int, h: int) -> str:
    if mode == "light":
        cols = ["#e3e7ea", "#b9c4cb", "#93a3ad", "#6c7e8a", "#4a5a66", "#2d3842"]
        acc = "#a8895f"
    else:
        cols = ["#1b2026", "#232a31", "#2c353d", "#363f48", "#414b55", "#4c5762"]
        acc = "#e2c58c"
    fr = [0.0, 0.46, 0.60, 0.72, 0.82, 0.90]
    out = [_head(w, h)]
    for i, col in enumerate(cols):
        y0 = h * fr[i]
        out.append(f'<rect x="0" y="{y0:.1f}" width="{w}" height="{h - y0:.1f}" fill="{col}"/>')
    out.append(f'<rect x="0" y="{h * 0.90 - h * 0.003:.1f}" width="{w}" height="{max(4, h * 0.004):.1f}" fill="{acc}"/>')
    out.append("</svg>")
    return "".join(out)


def traces(mode: str, w: int, h: int) -> str:
    c = DARK if mode == "dark" else LIGHT
    out = [_head(w, h), f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["bg0"]}"/>'
           f'<stop offset="1" stop-color="{c["bg1"]}"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>']
    step = h / 14
    for i in range(1, 14):
        out.append(f'<path d="M0 {i * step:.1f} H{w}" stroke="{c["ink"]}" stroke-opacity="0.06" stroke-width="{max(1.5, h / 1080):.1f}"/>')

    def path(dx: float) -> str:
        pts = []
        for x in range(0, w + 16, 16):
            t = (x - dx) / (w / 14.0)
            y = h * 0.52 + h * 0.16 * math.sin(t) + h * 0.06 * math.sin(2.3 * t + 1.0)
            pts.append(f"{x},{y:.1f}")
        return "M" + " L".join(pts)

    sw = max(4, h / 360)
    out.append(f'<path d="{path(0)}" fill="none" stroke="{c["ink"]}" stroke-opacity="0.55" stroke-width="{sw:.1f}"/>')
    out.append(f'<path d="{path(w * 0.045)}" fill="none" stroke="{c["accent"]}" stroke-width="{sw:.1f}"/></svg>')
    return "".join(out)


def svg(kind: str = "steel", mode: str = "dark", width: str = "3840", height: str = "2160") -> str:
    return {"steel": steel, "strata": strata, "traces": traces}[kind](mode, int(width), int(height))
