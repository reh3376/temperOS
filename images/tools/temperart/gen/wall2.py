"""Industrial wallpapers (ART-9.4), from simple and blocky to intricate: blocks, piperun, tanks, skyline, pid, timeline.

svg(kind, mode, width, height). Greys, bronze or straw for one accent, one cool blue. No text, no photographs.
"""

from __future__ import annotations

import math
import random

from . import scenes

THIRD_PARTY: list = []
P = {"dark": dict(bg0="#2b333b", bg1="#14181c", ink="#dde2e7", mid="#39424b", blue="#4f7fb5", acc="#e2c58c", mute="#8c97a2"),
     "light": dict(bg0="#eef0f2", bg1="#cdd4d9", ink="#2d3842", mid="#b9c4cb", blue="#3b6ea5", acc="#a8895f", mute="#5d6c77")}


def _head(w, h, p) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{p["bg0"]}"/><stop offset="1" stop-color="{p["bg1"]}"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>')


def blocks(mode, w, h) -> str:
    """Flat geometric plant: sawtooth sheds, stacks with steam blocks, a drum tank, silos, a cooling tower, a pipe bridge."""
    p, o = P[mode], []
    gy = h * 0.80
    u = min(w / 48, h / 20)
    ox = (w - 48 * u) / 2
    ink, blue = p["ink"], p["blue"]

    def rect(x, y, ww, hh, op, col=None):
        o.append(f'<rect x="{ox + x * u:.1f}" y="{gy - (y + hh) * u:.1f}" width="{ww * u:.1f}" height="{hh * u:.1f}" fill="{col or ink}" fill-opacity="{op}"/>')

    def poly(pts, op, col=None):
        o.append(f'<path d="M{" L".join(f"{ox + x * u:.1f} {gy - y * u:.1f}" for x, y in pts)} Z" fill="{col or ink}" fill-opacity="{op}"/>')

    def disc(cx, cy, r, op, col=None):
        o.append(f'<circle cx="{ox + cx * u:.1f}" cy="{gy - cy * u:.1f}" r="{r * u:.1f}" fill="{col or ink}" fill-opacity="{op}"/>')

    # pipe bridge behind everything
    rect(14, 7.2, 25, 0.5, 0.18)
    for x in (16, 21, 26, 31, 36):
        rect(x, 0, 0.5, 7.2, 0.14)
    # sawtooth shed
    rect(1.5, 0, 11, 5.2, 0.22)
    for k in range(4):
        x = 1.5 + k * 2.75
        poly([(x, 5.2), (x, 7.0), (x + 2.75, 5.2)], 0.30)
    for r in range(2):
        for c in range(7):
            rect(2.2 + c * 1.5, 1.6 + r * 1.7, 0.9, 0.9, 0.34)
    # stack with steam blocks
    poly([(13.5, 0), (14.2, 12.5), (15.8, 12.5), (16.5, 0)], 0.34)
    rect(14.15, 12.5, 1.7, 0.5, 0.50)
    rect(14.3, 13.4, 1.4, 1.1, 0.12)
    rect(14.9, 15.0, 1.7, 1.3, 0.09)
    rect(15.6, 16.9, 2.0, 1.5, 0.06)
    # drum tank
    rect(18, 0, 6, 5.6, 0.26)
    o.append(f'<ellipse cx="{ox + 21 * u:.1f}" cy="{gy - 5.6 * u:.1f}" rx="{3 * u:.1f}" ry="{0.8 * u:.1f}" fill="{ink}" fill-opacity="0.40"/>')
    rect(18, 1.9, 6, 0.18, 0.18)
    rect(18, 3.7, 6, 0.18, 0.18)
    rect(24.6, 0, 0.5, 5.6, 0.22)
    # silos
    for k, (x, hh) in enumerate(((26.5, 9.5), (29.6, 8.0))):
        hi = k == 0
        rect(x, 0, 2.6, hh, 0.72 if hi else 0.28, blue if hi else None)
        o.append(f'<path d="M{ox + x * u:.1f} {gy - hh * u:.1f} A{1.3 * u:.1f} {1.3 * u:.1f} 0 0 1 {ox + (x + 2.6) * u:.1f} {gy - hh * u:.1f} Z" fill="{blue if hi else ink}" fill-opacity="{0.82 if hi else 0.36}"/>')
        rect(x, hh * 0.45, 2.6, 0.16, 0.20, p["bg1"])
    # cooling tower
    poly([(35.5, 0), (36.4, 4.2), (36.0, 7.4), (36.9, 9.8), (41.4, 9.8), (42.3, 7.4), (41.9, 4.2), (42.8, 0)], 0.24)
    rect(36.4, 9.8, 5.0, 0.4, 0.38)
    # small sheds and a tank group on the right
    rect(43.4, 0, 3.8, 2.6, 0.24)
    poly([(43.4, 2.6), (45.3, 4.0), (47.2, 2.6)], 0.34)
    o.append(f'<rect x="0" y="{gy:.1f}" width="{w}" height="{h - gy:.1f}" fill="{ink}" fill-opacity="0.10"/>')
    o.append(f'<rect x="0" y="{gy:.1f}" width="{w}" height="{max(4, h * 0.004):.1f}" fill="{p["acc"]}"/>')
    dash = h * 0.012
    o.append(f'<path d="M0 {gy + (h - gy) * 0.55:.1f} H{w}" stroke="{ink}" stroke-opacity="0.22" stroke-width="{dash:.1f}" stroke-dasharray="{dash * 5:.1f} {dash * 4:.1f}"/>')
    return _head(w, h, p) + "".join(o) + "</svg>"


def piperun(mode, w, h) -> str:
    p, o = P[mode], []
    n = 5
    sw = max(10, h / 110)
    for k in range(n):
        off = k * sw * 2.6
        pts = []
        rows = 7
        for r in range(rows):
            y = h * (0.12 + 0.76 * r / (rows - 1)) + off * 0.0
            xa, xb = (w * 0.06 + off, w * 0.94 - off) if r % 2 == 0 else (w * 0.94 - off, w * 0.06 + off)
            pts += [(xa, y + off * 0.35), (xb, y + off * 0.35)]
        rad = h * 0.04
        d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            l1, l2 = math.dist((x0, y0), (x1, y1)), math.dist((x1, y1), (x2, y2))
            k1, k2 = min(rad, l1 / 2) / l1, min(rad, l2 / 2) / l2
            d.append(f"L{x1 + (x0 - x1) * k1:.1f} {y1 + (y0 - y1) * k1:.1f} Q{x1:.1f} {y1:.1f} {x1 + (x2 - x1) * k2:.1f} {y1 + (y2 - y1) * k2:.1f}")
        d.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
        blue = k == 2
        o.append(f'<path d="{" ".join(d)}" fill="none" stroke="{p["blue"] if blue else p["ink"]}" stroke-opacity="{0.8 if blue else 0.14}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>')
    rnd = random.Random(7)
    for _ in range(26):
        x, y = rnd.uniform(0.1, 0.9) * w, (0.12 + 0.76 * rnd.randint(0, 6) / 6) * h + 14
        o.append(f'<path d="M{x - 18:.1f} {y - 22:.1f} L{x + 18:.1f} {y + 22:.1f} V{y - 22:.1f} L{x - 18:.1f} {y + 22:.1f} Z" fill="{p["bg1"]}" stroke="{p["ink"]}" stroke-opacity="0.35" stroke-width="3"/>')
    return _head(w, h, p) + "".join(o) + "</svg>"


def tanks(mode, w, h) -> str:
    p, o = P[mode], []
    gy = h * 0.80
    specs = [(0.05, 0.13, 0.36), (0.22, 0.10, 0.50), (0.36, 0.15, 0.30), (0.55, 0.11, 0.56), (0.70, 0.13, 0.40), (0.86, 0.09, 0.28)]
    centers = []
    for i, (xf, wf, hf) in enumerate(specs):
        x, bw, bh = w * xf, w * wf, h * hf
        ry = bw * 0.14
        blue = i == 3
        fill = p["blue"] if blue else p["ink"]
        o.append(f'<path d="M{x:.1f} {gy - bh:.1f} V{gy - ry:.1f} A{bw / 2:.1f} {ry:.1f} 0 0 0 {x + bw:.1f} {gy - ry:.1f} V{gy - bh:.1f} Z" fill="{fill}" fill-opacity="{0.55 if blue else 0.16}" stroke="{p["ink"]}" stroke-opacity="0.5" stroke-width="3"/>')
        o.append(f'<ellipse cx="{x + bw / 2:.1f}" cy="{gy - bh:.1f}" rx="{bw / 2:.1f}" ry="{ry:.1f}" fill="{fill}" fill-opacity="{0.7 if blue else 0.26}" stroke="{p["ink"]}" stroke-opacity="0.6" stroke-width="3"/>')
        lv = (0.35, 0.80, 0.55, 0.92, 0.22, 0.66)[i]
        lh = (bh - ry) * lv + ry * 0.0
        ytop = gy - ry - (bh - ry) * lv
        cid = f"tk{i}"
        o.append(f'<clipPath id="{cid}"><path d="M{x:.1f} {gy - bh:.1f} V{gy - ry:.1f} A{bw / 2:.1f} {ry:.1f} 0 0 0 {x + bw:.1f} {gy - ry:.1f} V{gy - bh:.1f} Z"/></clipPath>'
                 f'<g clip-path="url(#{cid})"><rect x="{x:.1f}" y="{ytop:.1f}" width="{bw:.1f}" height="{gy - ytop + ry:.1f}" fill="{p["blue"]}" fill-opacity="{0.62 if blue else 0.40}"/>'
                 f'<ellipse cx="{x + bw / 2:.1f}" cy="{ytop:.1f}" rx="{bw / 2:.1f}" ry="{ry:.1f}" fill="{p["blue"]}" fill-opacity="{0.80 if blue else 0.55}"/></g>')
        for k in (1, 2):
            yy = gy - bh + bh * k / 3
            o.append(f'<path d="M{x:.1f} {yy:.1f} A{bw / 2:.1f} {ry:.1f} 0 0 0 {x + bw:.1f} {yy:.1f}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.18" stroke-width="2"/>')
        if i % 2 == 0:
            lx = x + bw + 10
            z = " ".join(f"L{lx + (14 if j % 2 else 0):.1f} {gy - 20 - j * (bh - 40) / 12:.1f}" for j in range(12))
            o.append(f'<path d="M{lx:.1f} {gy - 12:.1f} {z}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.4" stroke-width="2.5"/>')
        centers.append((x + bw / 2, gy - ry))
    for (ax, ay), (bx, by) in zip(centers, centers[1:]):
        o.append(f'<path d="M{ax:.1f} {gy + 40:.1f} H{bx:.1f}" stroke="{p["blue"]}" stroke-opacity="0.7" stroke-width="{h / 140:.1f}"/><path d="M{ax:.1f} {ay + 4:.1f} V{gy + 40:.1f} M{bx:.1f} {by + 4:.1f} V{gy + 40:.1f}" stroke="{p["ink"]}" stroke-opacity="0.4" stroke-width="{h / 220:.1f}"/>')
    o.append(f'<rect x="0" y="{gy + 90:.1f}" width="{w}" height="{max(4, h * 0.004):.1f}" fill="{p["acc"]}"/>')
    return _head(w, h, p) + "".join(o) + "</svg>"


def skyline(mode, w, h) -> str:
    p, o = P[mode], []
    rnd = random.Random(11)
    cols = ["#444e58", "#313a43", "#1f252b"] if mode == "dark" else ["#aab5bd", "#7f8e99", "#4f5e69"]
    sky0, sky1 = ("#10141a", "#3a4651") if mode == "dark" else ("#dfe4e8", "#f3f5f6")
    sky = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{sky0}"/><stop offset="1" stop-color="{sky1}"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>')
    layers = [(0.78, 0.9), (0.86, 1.0), (0.94, 1.1)]
    for li, (gyf, sc) in enumerate(layers):
        col = cols[li]
        gy, items, x = h * gyf, [], -w * 0.02
        while x < w:
            kind = rnd.choice(["stack", "column", "sphere", "rack", "tower"])
            bw = w * rnd.uniform(0.03, 0.06) * sc
            bh = h * rnd.uniform(0.10, 0.28) * sc * (1.2 - li * 0.25)
            if kind == "stack":
                items.append(f'<path d="M{x:.1f} {gy:.1f} L{x + bw * 0.2:.1f} {gy - bh:.1f} H{x + bw * 0.55:.1f} L{x + bw * 0.75:.1f} {gy:.1f} Z"/>')
            elif kind == "column":
                items.append(f'<rect x="{x:.1f}" y="{gy - bh:.1f}" width="{bw * 0.5:.1f}" height="{bh:.1f}"/><circle cx="{x + bw * 0.25:.1f}" cy="{gy - bh:.1f}" r="{bw * 0.25:.1f}"/>')
            elif kind == "sphere":
                r = bw * 0.55
                items.append(f'<circle cx="{x + r:.1f}" cy="{gy - r * 1.7:.1f}" r="{r:.1f}"/><path d="M{x + r * 0.5:.1f} {gy:.1f} L{x + r * 0.8:.1f} {gy - r * 1.2:.1f} M{x + r * 1.5:.1f} {gy:.1f} L{x + r * 1.2:.1f} {gy - r * 1.2:.1f}" stroke="{col}" stroke-width="9" fill="none"/>')
            elif kind == "rack":
                items.append(f'<rect x="{x:.1f}" y="{gy - bh * 0.55:.1f}" width="{bw * 1.6:.1f}" height="{bh * 0.09:.1f}"/><rect x="{x:.1f}" y="{gy - bh * 0.55:.1f}" width="9" height="{bh * 0.55:.1f}"/><rect x="{x + bw * 1.6 - 9:.1f}" y="{gy - bh * 0.55:.1f}" width="9" height="{bh * 0.55:.1f}"/>')
            else:
                items.append(f'<rect x="{x:.1f}" y="{gy - bh:.1f}" width="{bw * 0.45:.1f}" height="{bh:.1f}"/><rect x="{x - bw * 0.1:.1f}" y="{gy - bh * 0.7:.1f}" width="{bw * 0.65:.1f}" height="{bh * 0.10:.1f}"/><rect x="{x - bw * 0.1:.1f}" y="{gy - bh * 0.35:.1f}" width="{bw * 0.65:.1f}" height="{bh * 0.10:.1f}"/>')
            x += bw * rnd.uniform(1.0, 1.6)
        o.append(f'<g fill="{col}">{"".join(items)}<rect x="0" y="{gy:.1f}" width="{w}" height="{h - gy:.1f}"/></g>')
    o.append(f'<rect x="0" y="{h * 0.945:.1f}" width="{w}" height="{max(3, h * 0.003):.1f}" fill="{p["blue"]}" fill-opacity="0.7"/>')
    return sky + "".join(o) + "</svg>"


def pid(mode, w, h) -> str:
    p = P[mode]
    sw0 = w / 1920
    o = []
    step = w / 48
    for i in range(1, 48):
        o.append(f'<path d="M{i * step:.1f} 0 V{h}" stroke="{p["ink"]}" stroke-opacity="0.05" stroke-width="{1.5 * sw0:.1f}"/>')
    for j in range(1, int(h / step)):
        o.append(f'<path d="M0 {j * step:.1f} H{w}" stroke="{p["ink"]}" stroke-opacity="0.05" stroke-width="{1.5 * sw0:.1f}"/>')
    names = ["feed-hex", "cip", "reactor", "filling"]
    for i, nm in enumerate(names):
        ox, oy = (i % 2) * (w / 2), (i // 2) * (h / 2)
        o.append(f'<g transform="translate({ox + w * 0.02:.1f} {oy + h * 0.025:.1f}) scale({sw0 * 0.47:.4f})">')
        for e in scenes.SCENES[nm]():
            if e.layer == "fluid":
                x, y, ww, hh = e.rect
                cid = f"f{i}_{len(o)}"
                o.append(f'<clipPath id="{cid}"><path d="{e.clip}"/></clipPath><rect x="{x}" y="{y + hh * (1 - e.level):.1f}" width="{ww}" height="{hh * e.level:.1f}" fill="{p["blue"]}" fill-opacity="0.35" clip-path="url(#{cid})"/>')
                continue
            sw, op = scenes.STYLE.get(e.layer, (2.5, 0.6))
            o.append(f'<path d="{e.d}" fill="none" stroke="{p["ink"]}" stroke-opacity="{op * 0.8:.2f}" stroke-width="{sw * 1.5:.1f}" stroke-linejoin="round"/>')
        o.append("</g>")
    bw = 6 * sw0
    o.append(f'<rect x="{w * 0.012:.1f}" y="{h * 0.02:.1f}" width="{w * 0.976:.1f}" height="{h * 0.96:.1f}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.35" stroke-width="{bw:.1f}"/>')
    o.append(f'<path d="M{w / 2:.1f} {h * 0.02:.1f} V{h * 0.98:.1f} M{w * 0.012:.1f} {h / 2:.1f} H{w * 0.988:.1f}" stroke="{p["ink"]}" stroke-opacity="0.25" stroke-width="{3 * sw0:.1f}"/>')
    tx, ty = w * 0.80, h * 0.90
    o.append(f'<path d="M{tx:.1f} {ty:.1f} H{w * 0.988:.1f} V{h * 0.98:.1f} H{tx:.1f} Z M{tx:.1f} {ty + h * 0.04:.1f} H{w * 0.988:.1f} M{tx + w * 0.06:.1f} {ty:.1f} V{h * 0.98:.1f}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.3" stroke-width="{3 * sw0:.1f}"/>')
    return _head(w, h, p) + "".join(o) + "</svg>"


def timeline(mode, w, h) -> str:
    p, o = P[mode], []
    phases = [(0.04, 0.14, 0.05), (0.18, 0.18, 0.09), (0.36, 0.26, 0.05), (0.62, 0.16, 0.09), (0.78, 0.18, 0.05)]
    for xf, wf, op in phases:
        o.append(f'<rect x="{w * xf:.1f}" y="{h * 0.14:.1f}" width="{w * wf:.1f}" height="{h * 0.72:.1f}" fill="{p["ink"]}" fill-opacity="{op}"/>')
    for i in range(1, 12):
        o.append(f'<path d="M{w * 0.04:.1f} {h * (0.14 + 0.72 * i / 12):.1f} H{w * 0.96:.1f}" stroke="{p["ink"]}" stroke-opacity="0.06" stroke-width="{h / 540:.1f}"/>')

    def curve(f, dx=0.0, n=240):
        pts = []
        for i in range(n + 1):
            u = i / n
            x = w * (0.04 + 0.92 * u)
            y = h * f(max(0, u - dx))
            pts.append(f"{x:.1f},{y:.1f}")
        return "M" + " L".join(pts)

    def temp(u):  # charge, ramp, hold, cool, discharge
        if u < 0.15: return 0.80
        if u < 0.40: return 0.80 - 0.50 * (u - 0.15) / 0.25
        if u < 0.62: return 0.30 + 0.01 * math.sin(u * 60)
        if u < 0.80: return 0.30 + 0.45 * (u - 0.62) / 0.18
        return 0.75 + 0.02 * math.sin(u * 40)

    def level(u):
        return 0.72 - 0.30 * math.sin(min(1, max(0, (u - 0.1) / 0.5)) * math.pi) + 0.06 * (u > 0.8)

    sw = max(5, h / 300)
    o.append(f'<path d="{curve(temp)}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.8" stroke-width="{sw:.1f}" stroke-linejoin="round"/>')
    o.append(f'<path d="{curve(temp, 0.018)}" fill="none" stroke="{p["blue"]}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>')
    o.append(f'<path d="{curve(level)}" fill="none" stroke="{p["ink"]}" stroke-opacity="0.35" stroke-width="{sw * 0.7:.1f}"/>')
    o.append(f'<path d="{curve(level, 0.018)}" fill="none" stroke="{p["blue"]}" stroke-opacity="0.45" stroke-width="{sw * 0.7:.1f}"/>')
    o.append(f'<path d="M{w * 0.04:.1f} {h * 0.30:.1f} H{w * 0.96:.1f}" stroke="{p["acc"]}" stroke-opacity="0.8" stroke-width="{sw * 0.6:.1f}" stroke-dasharray="{h / 50:.1f} {h / 40:.1f}"/>')
    for xf in (0.18, 0.36, 0.62, 0.78):
        o.append(f'<path d="M{w * xf:.1f} {h * 0.12:.1f} V{h * 0.88:.1f}" stroke="{p["ink"]}" stroke-opacity="0.35" stroke-width="{h / 540:.1f}"/><circle cx="{w * xf:.1f}" cy="{h * 0.12:.1f}" r="{h / 90:.1f}" fill="{p["acc"]}"/>')
    return _head(w, h, p) + "".join(o) + "</svg>"


KINDS = {"blocks": blocks, "piperun": piperun, "tanks": tanks, "skyline": skyline, "pid": pid, "timeline": timeline}


def svg(kind: str = "blocks", mode: str = "dark", width: str = "3840", height: str = "2160") -> str:
    return KINDS[kind](mode, int(width), int(height))
