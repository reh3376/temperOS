"""Step 8 idle stills (ART-8.1): drift, rings and bands, each in dark and light.

svg(kind, mode, width, height). Low luminance, no motion, and only greys and one cool blue: no red, amber or green.
"""

from __future__ import annotations

import math

THIRD_PARTY: list = []
PAL = {"dark": dict(bg0="#1c2227", bg1="#0f1215", ink="#8c97a2", blue="#4f7fb5"),
       "light": dict(bg0="#c3ccd2", bg1="#a9b3ba", ink="#4a5a66", blue="#3b6ea5")}


def _bg(w: int, h: int, p: dict) -> str:
    return (f'<defs><radialGradient id="r" cx="0.5" cy="0.5" r="0.8"><stop offset="0" stop-color="{p["bg0"]}"/><stop offset="1" stop-color="{p["bg1"]}"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#r)"/>')


def drift(p: dict, w: int, h: int) -> str:
    out = []
    for k in range(5):
        pts = []
        for x in range(0, w + 16, 16):
            t = x / (w / 9.0) + k * 0.55
            y = h * (0.30 + 0.10 * k) + h * 0.05 * math.sin(t) + h * 0.02 * math.sin(2.1 * t)
            pts.append(f"{x},{y:.1f}")
        col, op = (p["blue"], 0.75) if k == 2 else (p["ink"], 0.35)
        out.append(f'<path d="M{" L".join(pts)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{max(3, h / 540):.1f}"/>')
    return "".join(out)


def rings(p: dict, w: int, h: int) -> str:
    cx, cy, base = w / 2, h / 2, min(w, h) * 0.06
    out = []
    for k in range(1, 8):
        col, op = (p["blue"], 0.7) if k == 4 else (p["ink"], 0.28)
        out.append(f'<circle cx="{cx + k * base * 0.12:.1f}" cy="{cy:.1f}" r="{k * base:.1f}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{max(3, h / 540):.1f}"/>')
    return "".join(out)


def bands(p: dict, w: int, h: int) -> str:
    out = []
    n = 9
    for k in range(n):
        y = h * (0.12 + 0.76 * k / n)
        hh = h * 0.76 / n * (0.35 + 0.65 * (k + 1) / n)
        col, op = (p["blue"], 0.55) if k == 5 else (p["ink"], 0.10 + 0.03 * k)
        out.append(f'<rect x="0" y="{y:.1f}" width="{w}" height="{hh:.1f}" fill="{col}" fill-opacity="{op:.2f}"/>')
    return "".join(out)


def svg(kind: str = "drift", mode: str = "dark", width: str = "3840", height: str = "2160") -> str:
    w, h, p = int(width), int(height), PAL[mode]
    body = {"drift": drift, "rings": rings, "bands": bands}[kind](p, w, h)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{_bg(w, h, p)}{body}</svg>'
