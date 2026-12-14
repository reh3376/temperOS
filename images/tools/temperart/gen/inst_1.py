"""Installer art options (ART-3.3), arena set 1: three ideas, each a banner (1920x300) and four slides (1920x1080).

svg(opt, mode, kind): kind is banner | welcome | installing | done | error. No words, no letters.
  opt 1 strata: a read-only core slab with role layers stacked on it, each layer stepped right like the mark's offset.
        welcome shows the stack as an outline plan; installing slides a layer into its place; done is the full stack with
        the accent layer on top; error shows a hatched layer slipped out of line and the rest unbuilt.
  opt 2 long traces: the mark's two stepped traces continue across the slide as a rising staircase, the lower trace
        lagging the upper. welcome is the mark with the road ahead as a faint plan; done has both traces complete;
        error cuts both traces with a diagonal slash through a gap (the "cut off" shape of the state glyphs).
  opt 3 settling: a measured value steps to a new setpoint and settles, an analog trace drawn like the Forge icon's.
        done is a settled flat line; error is an oscillation that grows, clips at a hatched limit and stops on a bar.
The error slides differ by shape (hatching, a slash, a cut, a stop bar), never by colour: no red, amber or green.
"""

from __future__ import annotations

import math

from . import marks

THIRD_PARTY: list = []
PAL = {"dark": dict(bg="#20262c", ink="#dde2e7", mute="#8c97a2", track="#39424b", acc="#e2c58c", main="#dde2e7", accent="#e2c58c"),
       "light": dict(bg="#e3e7ea", ink="#2d3842", mute="#5d6c77", track="#b9c4cb", acc="#a8895f", main="#2d3842", accent="#a8895f")}
ROUND = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'


def _mark(x: float, y: float, size: float, mode: str) -> str:
    c = marks.MODES[mode]
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 64:.4f})">{marks._shapes(4, c["main"], c["accent"])}</g>'


def _hatch(p: dict, pid: str = "h", gap: float = 18, line: float = 5) -> str:
    return (f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="{line}" height="{gap}" fill="{p["ink"]}"/></pattern>')


def _poly(pts) -> str:
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def _cut(pts, xa: float, xb: float):
    """The part of a polyline (x never decreasing) between xa and xb."""
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x2 < xa or x1 > xb:
            continue
        if x1 == x2:
            if xa <= x1 <= xb:
                out += [(x1, y1), (x2, y2)]
            continue
        a, b = max(x1, xa), min(x2, xb)
        ya = y1 + (y2 - y1) * (a - x1) / (x2 - x1)
        yb = y1 + (y2 - y1) * (b - x1) / (x2 - x1)
        out += [(a, ya), (b, yb)]
    clean = []
    for q in out:
        if not clean or (abs(q[0] - clean[-1][0]) > 1e-6 or abs(q[1] - clean[-1][1]) > 1e-6):
            clean.append(q)
    return clean


# ---------------------------------------------------------------- option 1: strata

def _strata_slide(p, mode, kind) -> str:
    W, H = 1920, 1080
    o = []
    core_w, core_h, lay_h, gap, step = 760, 120, 52, 16, 44
    x_core = (W - core_w - 4 * step) / 2
    y_core = 860 - core_h
    layers = [(x_core + k * step, y_core - gap - (k - 1) * (lay_h + gap) - lay_h) for k in range(1, 5)]
    size = 128
    o.append(_mark((W - size) / 2, 150, size, mode))
    o.append(f'<rect x="{x_core - 120:.1f}" y="872" width="{core_w + 4 * step + 240:.1f}" height="4" rx="2" fill="{p["mute"]}"/>')

    def solid(x, y, w, h, col, op=1.0):
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="8" fill="{col}" fill-opacity="{op}"/>'

    def plan(x, y, w, h, dash=True):
        d = ' stroke-dasharray="14 12"' if dash else ""
        return f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{w - 4}" height="{h - 4}" rx="7" fill="none" stroke="{p["mute"]}" stroke-opacity="0.55" stroke-width="4"{d}/>'

    ops = (0.62, 0.48, 0.36)
    if kind == "welcome":
        o.append(plan(x_core, y_core, core_w, core_h, dash=False))
        o += [plan(x, y, core_w, lay_h) for x, y in layers]
    elif kind == "done":
        o.append(solid(x_core, y_core, core_w, core_h, p["ink"], 0.85))
        o += [solid(x, y, core_w, lay_h, p["ink"], ops[i]) for i, (x, y) in enumerate(layers[:3])]
        o.append(solid(*layers[3], core_w, lay_h, p["acc"]))
    elif kind == "installing":
        o.append(solid(x_core, y_core, core_w, core_h, p["ink"], 0.85))
        o += [solid(x, y, core_w, lay_h, p["ink"], ops[i]) for i, (x, y) in enumerate(layers[:2])]
        x3, y3 = layers[2]
        o.append(plan(x3, y3, core_w, lay_h))
        o.append(plan(*layers[3], core_w, lay_h))
        o.append(solid(x3 + 250, y3, core_w, lay_h, p["ink"], ops[2]))   # sliding in along its own row
    else:  # error: layer two has slipped out of line and is hatched; the layers above it are not built
        o.append(f'<defs>{_hatch(p)}</defs>')
        o.append(solid(x_core, y_core, core_w, core_h, p["ink"], 0.85))
        o.append(solid(*layers[0], core_w, lay_h, p["ink"], ops[0]))
        x2, y2 = layers[1]
        o.append(plan(x2, y2, core_w, lay_h))
        o.append(plan(*layers[2], core_w, lay_h))
        o.append(plan(*layers[3], core_w, lay_h))
        sx, sy = x2 + 150, y2 + 26
        cx, cy = sx + core_w / 2, sy + lay_h / 2
        o.append(f'<g transform="rotate(-5 {cx:.1f} {cy:.1f})"><rect x="{sx:.1f}" y="{sy:.1f}" width="{core_w}" height="{lay_h}" rx="8" fill="{p["bg"]}"/>'
                 f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{core_w}" height="{lay_h}" rx="8" fill="url(#h)" fill-opacity="0.55"/>'
                 f'<rect x="{sx + 2:.1f}" y="{sy + 2:.1f}" width="{core_w - 4}" height="{lay_h - 4}" rx="7" fill="none" stroke="{p["ink"]}" stroke-width="4"/></g>')
    return "".join(o)


def _strata_banner(p, mode) -> str:
    W, H = 1920, 300
    o = [_mark(150, (H - 120) / 2, 120, mode)]
    hs = (44, 22, 18, 14, 12)
    gap, y = 10, 230
    for k, h in enumerate(hs):
        y -= h
        x = 400 + k * 36
        col, op = (p["acc"], 1.0) if k == len(hs) - 1 else (p["ink"], (0.85, 0.62, 0.48, 0.36)[k])
        o.append(f'<rect x="{x}" y="{y}" width="{W - x + 20}" height="{h}" rx="{min(6, h / 2)}" fill="{col}" fill-opacity="{op}"/>')
        y -= gap
    return "".join(o)


# ---------------------------------------------------------------- option 2: long traces

U = 2.6                      # one mark unit in pixels on a slide
SW = 7 * U


def _trace_pts(x0: float, y0: float, u: float, steps: int, run: float, rise: float, tail: float):
    """The mark's trace (M6 22 H26 V12 H50) continued: after the mark's own step, more steps of the same height."""
    pts = [(x0 + 6 * u, y0 + 22 * u), (x0 + 26 * u, y0 + 22 * u), (x0 + 26 * u, y0 + 12 * u)]
    x, y = x0 + 26 * u, y0 + 12 * u
    for _ in range(steps):
        x += run
        pts += [(x, y), (x, y - rise)]
        y -= rise
    pts.append((x + tail, y))
    return pts


def _two(pts, u):
    return pts, [(x + 6 * u, y + 26 * u) for x, y in pts]


def _traces_slide(p, mode, kind) -> str:
    W = 1920
    u = U
    x0, y0 = 325, 580
    top, low = _two(_trace_pts(x0, y0, u, 9, 44 * u, 10 * u, 44 * u), u)
    x_end = top[-1][0]
    o = []
    path = lambda pts, col, extra="": f'<path d="{_poly(pts)}" {ROUND} stroke="{col}" stroke-width="{SW:.1f}"{extra}/>'
    if kind == "welcome":
        xm = x0 + 50 * u
        o += [path(_cut(top, xm + 30, x_end), p["track"]), path(_cut(low, xm + 30 + 6 * u, x_end + 6 * u), p["track"])]
        o += [path(_cut(top, 0, xm), p["ink"]), path(_cut(low, 0, xm + 6 * u), p["acc"])]
    elif kind == "done":
        o += [path(top, p["ink"]), path(low, p["acc"])]
    elif kind == "installing":
        xa = top[0][0] + 0.6 * (x_end - top[0][0])
        o += [path(_cut(top, xa + 34, 1e9), p["track"]), path(_cut(low, xa - 36 + 34, 1e9), p["track"])]
        o += [path(_cut(top, 0, xa), p["ink"]), path(_cut(low, 0, xa - 36), p["acc"])]
    else:  # error: both traces cut, a slash through the gap, the rest a dashed plan
        xb = x0 + 26 * u + 5 * 44 * u        # the gap is centred on a riser, so each cut end is a clean run
        g = 40
        o += [path(_cut(top, xb + g, 1e9), p["track"], ' stroke-dasharray="0.1 34"'),
              path(_cut(low, xb + g, 1e9), p["track"], ' stroke-dasharray="0.1 34"')]
        o += [path(_cut(top, 0, xb - g), p["ink"]), path(_cut(low, 0, xb - g), p["acc"])]
        ya = min(y for x, y in _cut(top, xb - g, xb + g)) - 50
        yb = max(y for x, y in _cut(low, xb - g, xb + g)) + 50
        o.append(f'<path d="M{xb - 46:.1f} {yb:.1f} L{xb + 46:.1f} {ya:.1f}" {ROUND} stroke="{p["ink"]}" stroke-width="{SW:.1f}"/>')
    return "".join(o)


def _traces_banner(p, mode) -> str:
    u = 2.0
    x0, y0 = 150, 150 - 15 * u          # centres the pair of traces on the banner's height
    top, low = _two(_trace_pts(x0, y0, u, 3, 420, 10 * u, 600), u)
    return "".join(f'<path d="{_poly(pts)}" {ROUND} stroke="{col}" stroke-width="{7 * u:.1f}"/>' for pts, col in ((top, p["ink"]), (low, p["acc"])))


# ---------------------------------------------------------------- option 3: settling

def _response(x0, x1, xs, y_old, sp, amp_sign=1.0, k=0.0042, w=0.021, grow=False, n=480):
    pts = [(x0, y_old), (xs, y_old)]
    for i in range(1, n + 1):
        x = xs + (x1 - xs) * i / n
        t = x - xs
        if grow:
            env = 0.85 * math.exp(-0.008 * t) + 0.15 * math.exp(0.0042 * t)   # settles at first, then the swing grows
            y = sp + (y_old - sp) * env * math.cos(w * t)
        else:
            y = sp + (y_old - sp) * math.exp(-k * t) * math.cos(w * t)
        pts.append((x, y))
    return pts


def _settle_slide(p, mode, kind) -> str:
    x0, x1, xs = 260, 1660, 520
    y_old, sp = 760, 600
    size = 128
    o = [_mark((1920 - size) / 2, 170, size, mode)]
    hair = f'stroke="{p["mute"]}" stroke-width="3" fill="none" stroke-dasharray="12 12"'
    o.append(f'<path d="M{x0} {y_old} H{xs} V{sp} H{x1}" {hair}/>')
    sw = 12
    line = lambda pts, col, extra="": f'<path d="{_poly(pts)}" {ROUND} stroke="{col}" stroke-width="{sw}"{extra}/>'
    dot = lambda x, y: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{sw * 1.15:.1f}" fill="{p["acc"]}"/>'
    full = _response(x0, x1, xs, y_old, sp)
    if kind == "welcome":
        o.append(line(_cut(full, xs + 4, x1), p["track"]))
        o.append(line(_cut(full, x0, xs - 26), p["acc"]))
        o.append(dot(xs - 26, y_old))
    elif kind == "installing":
        xa = x0 + 0.6 * (x1 - x0)
        part = _cut(full, x0, xa)
        o.append(line(_cut(full, xa + 30, x1), p["track"]))
        o.append(line(part, p["acc"]))
        o.append(dot(*part[-1]))
    elif kind == "done":
        o.append(line(full, p["acc"]))
        o.append(dot(*full[-1]))
    else:  # error: the oscillation grows, meets the hatched limit, clips there and stops on a bar
        lim = sp - 190
        o.append(f'<defs>{_hatch(p, gap=16, line=4)}</defs>')
        o.append(f'<rect x="{x0}" y="{lim - 64}" width="{x1 - x0}" height="64" fill="url(#h)" fill-opacity="0.32"/>')
        o.append(f'<path d="M{x0} {lim} H{x1}" stroke="{p["ink"]}" stroke-width="4"/>')
        raw = _response(x0, x1, xs, y_old, sp, grow=True)
        clipped, hit = [], None
        for x, y in raw:
            if y <= lim:
                hit = x
                clipped.append((x, lim))
                break
            clipped.append((x, y))
        clipped.append((hit + 70, lim))
        lim_lo = max(y for _, y in clipped) + 40          # the low limit sits just under the deepest swing
        o.append(f'<path d="M{x0} {lim_lo:.1f} H{x1}" stroke="{p["ink"]}" stroke-width="4" stroke-opacity="0.5"/>')
        o.append(line(clipped, p["acc"]))
        bx = hit + 70 + 30
        o.append(f'<path d="M{bx:.1f} {lim - 46} V{lim + 46}" {ROUND} stroke="{p["ink"]}" stroke-width="{sw}"/>')
    return "".join(o)


def _settle_banner(p, mode) -> str:
    o = [_mark(150, 90, 120, mode)]
    x0, x1, xs = 400, 1920, 560
    y_old, sp = 200, 130
    o.append(f'<path d="M{x0} {y_old} H{xs} V{sp} H{x1}" stroke="{p["mute"]}" stroke-width="2.5" fill="none" stroke-dasharray="10 10"/>')
    pts = _response(x0, x1, xs, y_old, sp, k=0.006, w=0.028)
    o.append(f'<path d="{_poly(pts)}" {ROUND} stroke="{p["acc"]}" stroke-width="9"/>')
    return "".join(o)


# ----------------------------------------------------------------

SLIDES = {"1": _strata_slide, "2": _traces_slide, "3": _settle_slide}
BANNERS = {"1": _strata_banner, "2": _traces_banner, "3": _settle_banner}


def svg(opt: str = "1", mode: str = "dark", kind: str = "welcome") -> str:
    p = PAL[mode]
    if kind == "banner":
        w, h, body = 1920, 300, BANNERS[str(opt)](p, mode)
    else:
        w, h, body = 1920, 1080, SLIDES[str(opt)](p, mode, kind)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{p["bg"]}"/>{body}</svg>')
