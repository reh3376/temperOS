"""Installer art options (ART-3.3), arena set 3: horizon, strata and trend, each in dark and light.

svg(option, mode, slide): slide is banner (1920x300) or welcome, installing, done, error (1920x1080).
  option 1 horizon: the mark's two traces run on as hairlines to the screen edges. Installing: the accent line runs
           from the mark toward an empty ring. Done: it reaches the ring, which holds a check. Error: the line breaks,
           the far piece drops, and an outlined triangle stands over the break; the ring stays dashed.
  option 2 strata: the system laid down as layers across the foot of the screen. Installing: three layers laid, the
           fourth part-laid, the fifth only outlined. Done: all laid and capped, a ring with a check on the cap.
           Error: a fault cuts the layers and the far side drops, with a crossed square at the top of the fault.
  option 3 trend: a quiet trend chart under the mark. Welcome: the settling trace of the program icon, at rest.
           Installing: a staircase of set levels, followed to 60 %. Done: every level reached, a check at the end.
           Error: the trace swings wider and wider until it hits a hatched limit band and stops at an outlined diamond.
No words, no letters. The error is told by shape (a break, a fault, a divergence) and drawn in the neutral ink, never
in red, amber or green.
"""

from __future__ import annotations

import math

from . import marks

THIRD_PARTY: list = []
PAL = {"dark": dict(bg="#20262c", ink="#dde2e7", acc="#e2c58c", thin="#e2c58c", track="#39424b", mute="#8c97a2", band="#dde2e7"),
       "light": dict(bg="#e3e7ea", ink="#2d3842", acc="#a8895f", thin="#7d6038", track="#b9c4cb", mute="#5d6c77", band="#2d3842")}
SLIDES = ("banner", "welcome", "installing", "done", "error")


def _mark(cx: float, cy: float, size: float, p) -> str:
    return (f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({size / 64:.4f})">'
            f'{marks._shapes(4, p["ink"], p["acc"])}</g>')


def _check_ring(cx, cy, r, sw, p, fill_bg=True) -> str:
    bg = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{p["bg"]}"/>' if fill_bg else ""
    d = f"M{cx - 0.44 * r:.1f} {cy + 0.02 * r:.1f} L{cx - 0.12 * r:.1f} {cy + 0.33 * r:.1f} L{cx + 0.46 * r:.1f} {cy - 0.30 * r:.1f}"
    return (bg + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{p["ink"]}" stroke-width="{sw:.1f}"/>'
            f'<path d="{d}" fill="none" stroke="{p["ink"]}" stroke-width="{sw * 1.25:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')


def _bar_dot(cx, top, bot, dot, sw, p) -> str:
    return (f'<line x1="{cx:.1f}" y1="{top:.1f}" x2="{cx:.1f}" y2="{bot:.1f}" stroke="{p["ink"]}" stroke-width="{sw * 1.3:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{cx:.1f}" cy="{dot:.1f}" r="{sw * 0.95:.1f}" fill="{p["ink"]}"/>')


def _triangle(cx, cy, s, sw, p) -> str:
    """An outlined triangle with a bar and a dot, centred on (cx, cy), side s."""
    hgt = s * math.sqrt(3) / 2
    top, base = cy - hgt * 0.62, cy + hgt * 0.38
    d = f"M{cx:.1f} {top:.1f} L{cx + s / 2:.1f} {base:.1f} L{cx - s / 2:.1f} {base:.1f} Z"
    return (f'<path d="{d}" fill="{p["bg"]}" stroke="{p["ink"]}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            + _bar_dot(cx, top + hgt * 0.30, base - hgt * 0.30, base - hgt * 0.15, sw, p))


def _diamond(cx, cy, r, sw, p) -> str:
    d = f"M{cx:.1f} {cy - r:.1f} L{cx + r:.1f} {cy:.1f} L{cx:.1f} {cy + r:.1f} L{cx - r:.1f} {cy:.1f} Z"
    return (f'<path d="{d}" fill="{p["bg"]}" stroke="{p["ink"]}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            + _bar_dot(cx, cy - r * 0.45, cy + r * 0.12, cy + r * 0.40, sw, p))


def _crossed_square(cx, cy, r, sw, p) -> str:
    k = r * 0.48
    return (f'<rect x="{cx - r:.1f}" y="{cy - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" rx="{r * 0.14:.1f}" fill="{p["bg"]}" stroke="{p["ink"]}" stroke-width="{sw:.1f}"/>'
            f'<path d="M{cx - k:.1f} {cy - k:.1f} L{cx + k:.1f} {cy + k:.1f} M{cx + k:.1f} {cy - k:.1f} L{cx - k:.1f} {cy + k:.1f}" '
            f'stroke="{p["ink"]}" stroke-width="{sw * 1.25:.1f}" stroke-linecap="round"/>')


# ---------------------------------------------------------------- option 1: horizon
def horizon(p, slide, w, h) -> str:
    dark = p["bg"] == "#20262c"
    if slide == "banner":
        size, cx, cy, hw = 170.0, 250.0, h / 2, 2.0
    else:
        size, cx, cy, hw = 236.0, w / 2, h * 0.46, 2.6
    u = size / 64

    def X(g):
        return cx - size / 2 + g * u

    def Y(g):
        return cy - size / 2 + g * u

    gap = 7.5  # grid units between a stroke's round end and its hairline
    ink_op, acc_op = (0.42, 0.75) if dark else (0.5, 0.85)
    o = [_mark(cx, cy, size, p)]

    def hl(x1, y, x2, col, op, extra=""):
        return f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-opacity="{op}" stroke-width="{hw}" stroke-linecap="round"{extra}/>'

    o.append(hl(0, Y(22), X(6) - gap * u, p["ink"], ink_op))
    o.append(hl(X(50) + gap * u, Y(12), w, p["ink"], ink_op))
    o.append(hl(0, Y(48), X(12) - gap * u, p["thin"], acc_op))
    x_start = X(56) + gap * u
    ya = Y(38)
    if slide in ("banner", "welcome"):
        o.append(hl(x_start, ya, w, p["thin"], acc_op))
        return "".join(o)
    r = 34.0
    xt = w * 0.86
    dotted = ' stroke-dasharray="2 10"'
    if slide == "installing":
        xp = x_start + (xt - r - x_start) * 0.58
        o.append(hl(xp, ya, xt - r - 10, p["thin"], 0.75, dotted))
        o.append(f'<line x1="{x_start:.1f}" y1="{ya:.1f}" x2="{xp:.1f}" y2="{ya:.1f}" stroke="{p["thin"]}" stroke-width="{hw * 2:.1f}" stroke-linecap="round"/>')
        o.append(f'<circle cx="{xp:.1f}" cy="{ya:.1f}" r="{hw * 3.2:.1f}" fill="{p["thin"]}"/>')
        o.append(f'<circle cx="{xt:.1f}" cy="{ya:.1f}" r="{r:.1f}" fill="none" stroke="{p["ink"]}" stroke-opacity="{ink_op + 0.15:.2f}" stroke-width="3"/>')
        return "".join(o)
    if slide == "done":
        o.append(f'<line x1="{x_start:.1f}" y1="{ya:.1f}" x2="{xt - r - 10:.1f}" y2="{ya:.1f}" stroke="{p["thin"]}" stroke-width="{hw * 2:.1f}" stroke-linecap="round"/>')
        o.append(_check_ring(xt, ya, r, 3.4, p))
        return "".join(o)
    # error: the line snaps; the far piece hangs from the ring end, an outlined triangle stands under the break
    xb = x_start + (xt - r - x_start) * 0.42
    cut = 14
    sw2 = hw * 2
    o.append(f'<path d="M{x_start:.1f} {ya - sw2 / 2:.1f} H{xb + cut / 2:.1f} L{xb - cut / 2:.1f} {ya + sw2 / 2:.1f} H{x_start:.1f} Z" fill="{p["thin"]}"/>')
    xh, yh = xb + 70, ya + 150
    o.append(f'<line x1="{xt - r - 10:.1f}" y1="{ya:.1f}" x2="{xh:.1f}" y2="{yh:.1f}" stroke="{p["mute"]}" stroke-width="{sw2:.1f}" stroke-linecap="butt"/>')
    o.append(f'<circle cx="{xt:.1f}" cy="{ya:.1f}" r="{r:.1f}" fill="none" stroke="{p["ink"]}" stroke-opacity="{ink_op:.2f}" stroke-width="3" stroke-dasharray="6 9"/>')
    o.append(_triangle(xb - 20, ya + 112, 104, 4.4, p))
    return "".join(o)


# ---------------------------------------------------------------- option 2: strata
def _bands(w, h, slide):
    if slide == "banner":
        heights, gap = (32, 22, 14), 5
    else:
        heights, gap = (118, 84, 64, 50, 40), 10
    out, y = [], h
    for hh in heights:
        out.append((y - hh, hh))
        y -= hh + gap
    return out  # bottom first


def strata(p, slide, w, h) -> str:
    dark = p["bg"] == "#20262c"
    ops = (0.17, 0.14, 0.115, 0.095, 0.08) if dark else (0.20, 0.165, 0.135, 0.11, 0.09)
    edge_op = 0.38 if dark else 0.45
    bands = _bands(w, h, slide)
    o = []

    def band(y, hh, op, x0=0.0, x1=None, outline=False):
        x1 = w if x1 is None else x1
        if outline:
            return (f'<rect x="{x0 + 2:.1f}" y="{y + 1:.1f}" width="{x1 - x0 - 4:.1f}" height="{hh - 2:.1f}" fill="none" stroke="{p["band"]}" '
                    f'stroke-opacity="{edge_op:.2f}" stroke-width="2" stroke-dasharray="10 10"/>')
        return (f'<rect x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0:.1f}" height="{hh:.1f}" fill="{p["band"]}" fill-opacity="{op}"/>'
                f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{p["band"]}" stroke-opacity="{edge_op:.2f}" stroke-width="2"/>')

    if slide == "banner":
        for (y, hh), op in zip(bands, ops):
            o.append(band(y, hh, op))
        top = bands[-1][0]
        o.append(f'<line x1="0" y1="{top:.1f}" x2="{w}" y2="{top:.1f}" stroke="{p["thin"]}" stroke-width="2.5"/>')
        o.append(_mark(220, 112, 150, p))
        return "".join(o)

    top = bands[-1][0]
    mark = _mark(w / 2, top * 0.50, 236, p)
    if slide == "welcome":
        for (y, hh), op in zip(bands, ops):
            o.append(band(y, hh, op))
        return mark + "".join(o)
    if slide == "installing":
        for i, ((y, hh), op) in enumerate(zip(bands, ops)):
            if i < 3:
                o.append(band(y, hh, op))
            elif i == 3:
                xe = w * 0.6
                o.append(band(y, hh, op, outline=True))
                o.append(band(y, hh, op, x1=xe))
                o.append(f'<line x1="{xe:.1f}" y1="{y:.1f}" x2="{xe:.1f}" y2="{y + hh:.1f}" stroke="{p["thin"]}" stroke-width="5" stroke-linecap="round"/>')
            else:
                o.append(band(y, hh, op, outline=True))
        return mark + "".join(o)
    if slide == "done":
        for (y, hh), op in zip(bands, ops):
            o.append(band(y, hh, op))
        o.append(f'<line x1="0" y1="{top:.1f}" x2="{w}" y2="{top:.1f}" stroke="{p["thin"]}" stroke-width="2.5"/>')
        o.append(_check_ring(w / 2, top, 34, 3.4, p))
        return mark + "".join(o)
    # error: a fault through the laid layers; the far side has dropped. Layers 4 and 5 were never finished.
    fx_top, fx_bot, drop = w * 0.60, w * 0.55, 54
    y_lo = bands[3][0] - 20
    left = f"M0 {y_lo:.1f} L{fx_top:.1f} {y_lo:.1f} L{fx_bot:.1f} {h} L0 {h} Z"
    right = f"M{fx_top:.1f} {y_lo:.1f} L{w} {y_lo:.1f} L{w} {h} L{fx_bot:.1f} {h} Z"
    layers = []
    for i, ((y, hh), op) in enumerate(zip(bands, ops)):
        if i < 3:
            layers.append(band(y, hh, op))
        elif i == 3:
            layers.append(band(y, hh, op, x1=w * 0.42))
    body = "".join(layers)
    o.append(f'<defs><clipPath id="fl"><path d="{left}"/></clipPath><clipPath id="fr"><path d="{right}"/></clipPath></defs>')
    o.append(f'<g clip-path="url(#fl)">{body}</g>')
    o.append(f'<g transform="translate(0 {drop})"><g clip-path="url(#fr)">{body}</g></g>')
    # the fault line, extended a little above the layers
    k = (fx_bot - fx_top) / (h - y_lo)
    ytop = y_lo - 70
    xtop = fx_top + k * (ytop - y_lo)
    o.append(f'<line x1="{xtop:.1f}" y1="{ytop:.1f}" x2="{fx_bot:.1f}" y2="{h}" stroke="{p["ink"]}" stroke-width="3.2" stroke-linecap="round"/>')
    o.append(_crossed_square(xtop, ytop - 52, 40, 4.0, p))
    return mark + "".join(o)


# ---------------------------------------------------------------- option 3: trend
def _settle(f: float, amp: float, w_: float = 24.0, k: float = 5.5) -> float:
    return amp * math.exp(-k * f) * math.cos(w_ * f)


LEVELS = (0.14, 0.32, 0.50, 0.68, 0.86)
STEP_AT = (0.0, 0.18, 0.38, 0.58, 0.76)


def _stair(f: float) -> float:
    lv = LEVELS[0]
    for at, level in zip(STEP_AT, LEVELS):
        if f >= at:
            lv = level
    return lv


def _follow(n: int, unstable_from: float | None = None) -> list[float]:
    zeta, wn = 0.40, 2 * math.pi / 0.07
    x, v, dt, out = LEVELS[0], 0.0, 1.0 / n, []
    for i in range(n + 1):
        out.append(x)
        f = i * dt
        sp = _stair(f)
        z = zeta if unstable_from is None or f < unstable_from else -0.045
        for _ in range(8):
            a = wn * wn * (sp - x) - 2 * z * wn * v
            v += a * dt / 8
            x += v * dt / 8
    return out


def trend(p, slide, w, h) -> str:
    dark = p["bg"] == "#20262c"
    if slide == "banner":
        x0, x1, yt, yb = 430.0, w - 60.0, 60.0, 240.0
        mark = _mark(220, h / 2, 150, p)
    else:
        x0, x1, yt, yb = w * 0.12, w * 0.88, h * 0.42, h * 0.84
        mark = _mark(w / 2, h * 0.235, 170, p)
    cw = x1 - x0
    grid_op = 1.0
    o = [mark]
    for k in range(5):
        yy = yt + (yb - yt) * k / 4
        o.append(f'<line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{p["track"]}" stroke-opacity="{grid_op}" stroke-width="{2.4 if k == 4 else 1.4}"/>')
    if slide != "banner":
        for k in range(1, 8):
            xx = x0 + cw * k / 8
            o.append(f'<line x1="{xx:.1f}" y1="{yt:.1f}" x2="{xx:.1f}" y2="{yb:.1f}" stroke="{p["track"]}" stroke-opacity=".55" stroke-width="1.2"/>')
    pad = (yb - yt) * 0.07

    def X(f):
        return x0 + cw * f

    def Y(level):
        return yb - pad - (yb - yt - 2 * pad) * level

    tw = 4.5 if slide == "banner" else 5.5

    def path(pts, col=None, width=tw, extra=""):
        return (f'<path d="M{" L".join(f"{X(f):.1f} {Y(v):.1f}" for f, v in pts)}" fill="none" stroke="{col or p["thin"]}" '
                f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    if slide in ("banner", "welcome"):
        n = 360
        amp = 0.42 if slide == "welcome" else 0.40
        pts = [(i / n, 0.5 + _settle(i / n, amp, 30.0 if slide == "banner" else 24.0, 6.0 if slide == "banner" else 5.5)) for i in range(n + 1)]
        o.append(path(pts))
        return "".join(o)

    dash = ' stroke-dasharray="9 9"'
    stair = []
    for i, (at, level) in enumerate(zip(STEP_AT, LEVELS)):
        end = STEP_AT[i + 1] if i + 1 < len(STEP_AT) else 1.0
        stair += [(at, level), (end, level)]
    o.append(path(stair, p["mute"], 1.8, dash))
    n = 1000
    if slide in ("installing", "done"):
        resp = _follow(n)
        upto = 0.6 if slide == "installing" else 1.0
        m = int(n * upto)
        o.append(path([(i / n, resp[i]) for i in range(0, m + 1, 2)]))
        if slide == "installing":
            xp = X(upto)
            o.append(f'<line x1="{xp:.1f}" y1="{yt:.1f}" x2="{xp:.1f}" y2="{yb:.1f}" stroke="{p["mute"]}" stroke-opacity=".7" stroke-width="1.6"/>')
            o.append(f'<circle cx="{xp:.1f}" cy="{Y(resp[m]):.1f}" r="{tw * 1.7:.1f}" fill="{p["ink"]}"/>')
        else:
            o.append(_check_ring(X(1.0), Y(resp[-1]), 34, 3.4, p))
        return "".join(o)
    # error: from the third level on, the loop goes unstable; the swing grows into the hatched limit band and stops there
    limit = 0.94
    hatch_id = "hz"
    o.insert(0, f'<defs><pattern id="{hatch_id}" patternUnits="userSpaceOnUse" width="16" height="16" patternTransform="rotate(45)">'
                f'<line x1="0" y1="0" x2="0" y2="16" stroke="{p["ink"]}" stroke-opacity="{0.30 if dark else 0.34}" stroke-width="3"/></pattern></defs>')
    o.append(f'<rect x="{x0:.1f}" y="{yt:.1f}" width="{cw:.1f}" height="{Y(limit) - yt:.1f}" fill="url(#{hatch_id})"/>')
    o.append(f'<line x1="{x0:.1f}" y1="{Y(limit):.1f}" x2="{x1:.1f}" y2="{Y(limit):.1f}" stroke="{p["ink"]}" stroke-opacity=".55" stroke-width="2"/>')
    resp = _follow(n, unstable_from=0.20)
    pts, stop = [], None
    for i in range(0, n + 1):
        v = resp[i]
        if v >= limit:
            stop = i
            break
        pts.append((i / n, max(v, 0.0)))
    if stop is None:
        stop = n
    # saturate briefly on the limit, then the trace ends
    sat = min(n, stop + 25)
    pts += [(stop / n, limit), (sat / n, limit)]
    o.append(path(pts[::1]))
    o.append(_diamond(X(sat / n) + 64, Y(limit) - 6, 44, 4.0, p))
    return "".join(o)


def svg(option: str = "1", mode: str = "dark", slide: str = "welcome") -> str:
    if slide not in SLIDES:
        raise ValueError(f"slide must be one of {SLIDES}")
    w, h = (1920, 300) if slide == "banner" else (1920, 1080)
    p = PAL[mode]
    body = {"1": horizon, "2": strata, "3": trend}[str(option)](p, slide, w, h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{p["bg"]}"/>{body}</svg>')
