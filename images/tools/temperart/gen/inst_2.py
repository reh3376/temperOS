"""Installer art options (ART-3.3), arena set 2: three ideas, each a banner and four slides, no words or letters.

svg(option, kind, mode). kind is banner (1920x300) or welcome, installing, done, error (1920x1080).
Each slide is told apart by shape, never by colour (ISA-101): done ends in a ring with a check, error shows a
break, a tilt or a fracture and a triangle with a bar and a dot. The colours are the same on every slide.

option 1, traces: the mark's two stepped traces run on across the screen. Installing is a staircase of five
  stages with waypoints; done closes the offset between the traces; error cuts the trace and drops the rest.
option 2, core and layers: a core slab under four signed layers, each shifted as the mark's accent is.
  Installing lowers the third layer into its slot; done binds the stack and seals it; error tips a layer off.
option 3, steel bar: a bar of steel taking its temper colours from left to right along a gauge.
  Installing shows the temper front at 60%; done is the whole bar tempered; error is the bar fractured.
"""

from __future__ import annotations

from . import marks

THIRD_PARTY: list = []
P = {
    "dark": dict(bg0="#262d34", bg1="#1a1f24", ink="#dde2e7", mute="#8c97a2", track="#3d4650", acc="#e2c58c",
                 line="#e2c58c", raw="#4b555f", hi="#dde2e7", temper=("#e8d19e", "#c0894d", "#7b5d8e", "#4f7fb5")),
    "light": dict(bg0="#eceff1", bg1="#d6dce0", ink="#2d3842", mute="#566570", track="#b9c4cb", acc="#a8895f",
                  line="#7d6038", raw="#b3bdc4", hi="#ffffff", temper=("#7d6038", "#7d6038", "#7d6038", "#7d6038")),
}
SIZES = {"banner": (1920, 300)}


def _head(w: int, h: int, p: dict, defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>'
            f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["bg0"]}"/>'
            f'<stop offset="1" stop-color="{p["bg1"]}"/></linearGradient>{defs}</defs>'
            f'<rect width="{w}" height="{h}" fill="url(#bg)"/>')


def _mark(x: float, y: float, size: float, mode: str, op: float = 1.0) -> str:
    c = marks.MODES[mode]
    o = f' opacity="{op}"' if op < 1 else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 64:.4f})"{o}>'
            f'{marks._shapes(4, c["main"], c["accent"])}</g>')


def _corner(mode: str) -> str:
    return _mark(88, 72, 84, mode)


def _line(d: str, col: str, sw: float, extra: str = "") -> str:
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round"{extra}/>')


def _check(cx: float, cy: float, r: float, p: dict, sw: float = 6) -> str:
    """Done: a ring with a check inside."""
    k = r * 0.5
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{p["ink"]}" stroke-width="{sw}"/>'
            + _line(f"M{cx - k:.1f} {cy + 0.05 * r:.1f} L{cx - 0.15 * r:.1f} {cy + k * 0.8:.1f} L{cx + k:.1f} {cy - k * 0.7:.1f}",
                    p["ink"], sw))


def _warn(cx: float, cy: float, s: float, p: dict, sw: float = 6) -> str:
    """Error: a triangle with a bar and a dot, drawn as shapes."""
    h = s * 0.87
    tri = f"M{cx} {cy - h * 0.62:.1f} L{cx + s / 2:.1f} {cy + h * 0.38:.1f} L{cx - s / 2:.1f} {cy + h * 0.38:.1f} Z"
    return (_line(tri, p["ink"], sw)
            + _line(f"M{cx} {cy - h * 0.28:.1f} V{cy + h * 0.06:.1f}", p["ink"], sw * 1.2)
            + f'<circle cx="{cx}" cy="{cy + h * 0.21:.1f}" r="{sw * 0.85:.1f}" fill="{p["ink"]}"/>')


# ---------------- option 1: traces ----------------

def _stairs(x0, x1, y0, rise, n):
    """Points of an n-stage staircase: run, rise, run ... ending with a run."""
    run = (x1 - x0) / n
    pts, y = [(x0, y0)], y0
    for i in range(1, n):
        pts += [(x0 + i * run, y), (x0 + i * run, y - rise)]
        y -= rise
    pts.append((x1, y))
    return pts


def _cut(pts, f):
    """The polyline up to fraction f of its x span (x is monotone)."""
    xa, xb = pts[0][0], pts[-1][0]
    xt = xa + (xb - xa) * f
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        if b[0] <= xt:
            out.append(b)
        else:
            out.append((xt, a[1]))
            break
    return out


def _d(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def o1(kind, mode, p, w, h) -> str:
    o = []
    if kind == "welcome":
        M, mx, my = 300, 810, 390
        sc = M / 64

        def X(u): return mx + u * sc

        def Y(v): return my + v * sc

        for dx, dy, col, op in ((0, 0, p["ink"], 0.42), (6, 26, p["acc"], 0.62)):
            left = f"M-10 {Y(32 + dy):.1f} H{X(-70 + dx):.1f} V{Y(22 + dy):.1f} H{X(6 + dx):.1f}"
            right = f"M{X(50 + dx):.1f} {Y(12 + dy):.1f} H{X(140 + dx):.1f} V{Y(2 + dy):.1f} H1930"
            o.append(_line(left, col, 3, f' opacity="{op}"') + _line(right, col, 3, f' opacity="{op}"'))
        o.append(_mark(mx, my, M, mode))
        return "".join(o)
    if kind == "banner":
        M, mx, my = 150, 96, 75
        sc = M / 64
        o.append('<g mask="url(#fm)">')
        for dx, dy, col, op in ((0, 0, p["ink"], 0.55), (6, 26, p["acc"], 0.75)):
            xs = mx + (50 + dx) * sc
            y_hi, y_lo = my + (12 + dy) * sc, my + (22 + dy) * sc
            d = (f"M{xs:.1f} {y_hi:.1f} H620 V{y_lo:.1f} H980 V{y_hi:.1f} H1340 V{y_lo:.1f} H1700 V{y_hi:.1f} H1930")
            o.append(_line(d, col, 3.5, f' opacity="{op}"'))
        o.append("</g>")
        o.append(_mark(mx, my, M, mode))
        return "".join(o)

    sw, dx, dy = 8, 30, 54
    x0, x1, y0, rise, n = 300, 1640, 720, 78, 5
    ink = _stairs(x0, x1, y0, rise, n)
    acc = _stairs(x0 + dx, x1 + dx, y0 + dy, rise, n)
    run = (x1 - x0) / n
    way = [(x0 + i * run, y0 - (i - 1) * rise - rise / 2) for i in range(1, n)]
    o.append(_corner(mode))
    if kind == "installing":
        o.append(_line(_d(ink), p["track"], sw * 0.6, ' stroke-dasharray="2 16"'))
        o.append(_line(_d(acc), p["track"], sw * 0.6, ' stroke-dasharray="2 16"'))
    if kind == "installing":
        f = 0.5
        a = _cut(ink, f)
        o.append(_line(_d(_cut(acc, f - 0.06)), p["acc"], sw))
        o.append(_line(_d(a), p["ink"], sw))
        for i, (wx, wy) in enumerate(way):
            done = wx < a[-1][0]
            o.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="11" fill="{p["ink"] if done else p["bg1"]}" stroke="{p["ink"]}" stroke-width="4"/>')
        hx, hy = a[-1]
        o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="22" fill="none" stroke="{p["ink"]}" stroke-width="4"/>')
        o.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="9" fill="{p["ink"]}"/>')
    elif kind == "done":
        yE = ink[-1][1]
        acc_c = acc[:-1] + [(acc[-1][0] - run * 0.55, acc[-1][1]), (acc[-1][0] - run * 0.55, yE), (x1, yE)]
        o.append(_line(_d(acc_c), p["acc"], sw))
        o.append(_line(_d(ink), p["ink"], sw))
        for wx, wy in way:
            o.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="11" fill="{p["ink"]}" stroke="{p["ink"]}" stroke-width="4"/>')
        o.append(_check(x1 + 70, yE, 48, p, 7))
    elif kind == "error":
        f = 0.5
        a = _cut(ink, f)
        hx, hy = a[-1]
        o.append(_line(_d(_cut(acc, f - 0.14)), p["acc"], sw))
        o.append(_line(_d(a), p["ink"], sw))
        o.append(_line(f"M{hx:.1f} {hy - 26:.1f} V{hy + 26:.1f}", p["ink"], sw))          # terminator
        gx, drop = 70, 90
        rest = [(hx + gx, hy + drop)] + [(x + gx, y + drop) for x, y in ink if x > hx]
        o.append(_line(_d(rest), p["mute"], sw * 0.75, ' stroke-dasharray="22 18"'))
        o.append(_line(f"M{hx + gx:.1f} {hy + drop - 26:.1f} V{hy + drop + 26:.1f}", p["mute"], sw * 0.75))
        for wx, wy in way:
            if wx < hx:
                o.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="11" fill="{p["ink"]}" stroke="{p["ink"]}" stroke-width="4"/>')
        o.append(_warn(hx + 25, hy - 150, 128, p, 7))
    return "".join(o)


# ---------------- option 2: core and layers ----------------

def o2(kind, mode, p, w, h) -> str:
    o = []
    if kind == "banner":
        y, shift = 236, 0
        o.append('<g mask="url(#fm)">')
        o.append(f'<rect x="300" y="{y}" width="1700" height="30" rx="6" fill="{p["ink"]}" opacity="0.85"/>')
        for i in range(4):
            y -= 26
            shift += 60
            o.append(f'<rect x="{300 + shift}" y="{y}" width="1700" height="14" rx="4" fill="{p["temper"][i]}" opacity="0.85"/>')
        o.append("</g>")
        o.append(_mark(96, 75, 150, mode))
        return "".join(o)
    Lw, core_h, lay_h, gap, step = 900, 60, 26, 16, 40
    x0, base = (w - Lw - 4 * step) / 2, 830
    slots = [(x0, base - core_h, core_h)]
    y = base - core_h
    for i in range(4):
        y -= gap + lay_h
        slots.append((x0 + (i + 1) * step, y, lay_h))

    def slab(i, op=1.0, dy=0.0, extra=""):
        x, yy, hh = slots[i]
        col = p["ink"] if i == 0 else p["temper"][i - 1]
        return f'<rect x="{x:.1f}" y="{yy + dy:.1f}" width="{Lw}" height="{hh}" rx="{6 if i == 0 else 5}" fill="{col}" opacity="{op}"{extra}/>'

    def ghost(i, dash=True):
        x, yy, hh = slots[i]
        da = ' stroke-dasharray="14 12"' if dash else ""
        return (f'<rect x="{x:.1f}" y="{yy:.1f}" width="{Lw}" height="{hh}" rx="5" fill="none" '
                f'stroke="{p["mute"]}" stroke-width="3" opacity="0.7"{da}/>')

    if kind == "welcome":
        o.append(_mark(850, 250, 220, mode))
        o.append(slab(0))
        for i in range(1, 5):
            o.append(ghost(i, dash=False))
        return "".join(o)
    o.append(_corner(mode))
    if kind == "installing":
        o += [slab(0), slab(1), slab(2), ghost(3), ghost(4)]
        x, yy, hh = slots[3]
        lift = 110
        o.append(slab(3, 1.0, -lift))
        for gx in (x + 60, x + Lw - 60):
            o.append(_line(f"M{gx} {yy - lift + hh + 14} V{yy - 12}", p["mute"], 3, ' stroke-dasharray="6 10"'))
            o.append(_line(f"M{gx - 12} {yy - 24} L{gx} {yy - 10} L{gx + 12} {yy - 24}", p["mute"], 3))
    elif kind == "done":
        o += [slab(i) for i in range(5)]
        xr = slots[4][0] + Lw + 34
        ytop, ybot = slots[4][1], base
        o.append(_line(f"M{xr - 14} {ytop} H{xr} V{ybot} H{xr - 14}", p["ink"], 5))
        o.append(_check(xr + 96, (ytop + ybot) / 2, 46, p, 7))
    elif kind == "error":
        o += [slab(0), slab(1), slab(2), ghost(3), ghost(4)]
        x, yy, hh = slots[3]
        px, py = x + 30, slots[2][1]                 # pivot: left end resting on the layer below
        o.append(f'<g transform="rotate(-7 {px:.1f} {py:.1f})"><rect x="{px:.1f}" y="{py - hh:.1f}" width="{Lw}" height="{hh}" rx="5" '
                 f'fill="{p["temper"][2]}"/></g>')
        o.append(_warn(x + Lw + 150, yy - 170, 128, p, 7))
    return "".join(o)


# ---------------- option 3: steel bar ----------------

def _temper_grad(p, mode, x0, x1, gid="tg") -> str:
    stops = (0, 0.35, 0.7, 1)
    if mode == "dark":
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip(stops, p["temper"]))
    else:
        s = f'<stop offset="0" stop-color="{p["acc"]}"/><stop offset="1" stop-color="{p["line"]}"/>'
    return f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">{s}</linearGradient>'


def _gauge(x0, x1, y, p, n=20) -> str:
    o = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        L = 26 if i % 5 == 0 else 12
        o.append(f"M{x:.1f} {y} V{y + L}")
    return _line(" ".join(o), p["mute"], 3, ' opacity="0.75"')


def o3(kind, mode, p, w, h) -> str:
    o = []
    if kind == "banner":
        x0, x1 = 300, 1920
        o.append(f'<rect x="{x0}" y="144" width="{x1 - x0}" height="12" rx="6" fill="url(#tg)"/>')
        o.append(_gauge(x0, 1880, 176, p, 32))
        o.append(_mark(96, 75, 150, mode))
        return "".join(o)
    x0, x1, yc, bh = 260, 1660, 580, 48
    if kind == "welcome":
        o.append(_mark(850, 260, 220, mode))
        o.append(f'<rect x="{x0}" y="{yc - 5}" width="{x1 - x0}" height="10" rx="5" fill="url(#tg)"/>')
        o.append(_gauge(x0, x1, yc + 34, p))
        return "".join(o)
    o.append(_corner(mode))
    top, bot = yc - bh / 2, yc + bh / 2

    def bar(xa, xb, fill):
        return f'<rect x="{xa:.1f}" y="{top}" width="{xb - xa:.1f}" height="{bh}" rx="6" fill="{fill}"/>'

    def sheen(xa, xb):
        return _line(f"M{xa + 10:.1f} {top + 9} H{xb - 10:.1f}", p["hi"], 3, ' opacity="0.28"')

    o.append(_gauge(x0, x1, bot + 30, p))
    if kind == "installing":
        xf = x0 + 0.6 * (x1 - x0)
        o.append(bar(x0, x1, p["raw"]))
        o.append(f'<rect x="{x0}" y="{top}" width="{xf - x0:.1f}" height="{bh}" rx="6" fill="url(#tg)"/>')
        o.append(f'<rect x="{xf - 40:.1f}" y="{top}" width="80" height="{bh}" fill="url(#front)"/>')
        o.append(sheen(x0, x1))
        o.append(f'<path d="M{xf:.1f} {bot + 70} l-18 30 h36 Z" fill="{p["ink"]}"/>')
    elif kind == "done":
        o.append(bar(x0, x1, "url(#tg)"))
        o.append(sheen(x0, x1))
        o.append(_check(x1 + 110, yc, 50, p, 7))
    elif kind == "error":
        xc = x0 + 0.55 * (x1 - x0)
        zz = [(0, 0), (24, 8), (-16, 17), (22, 26), (-14, 36), (10, 48)]
        crack = [(xc + dx, top + dy) for dx, dy in zz]
        left = [(x0 + 6, top)] + crack + [(x0 + 6, bot)]
        o.append(f'<path d="{_d(left)} Z" fill="url(#tg)" stroke="url(#tg)" stroke-width="2" stroke-linejoin="round"/>')
        gapx = 64
        right = [(x + gapx, y) for x, y in crack] + [(x1 - 6, bot), (x1 - 6, top)]
        o.append(f'<g transform="rotate(-4 {xc + gapx:.1f} {top}) translate(10 -6)"><path d="{_d(right)} Z" fill="{p["raw"]}" '
                 f'stroke="{p["raw"]}" stroke-width="2" stroke-linejoin="round"/></g>')
        o.append(_line(f"M{x0 + 16} {top + 9} H{xc - 20:.1f}", p["hi"], 3, ' opacity="0.28"'))
        o.append(_warn(xc + 22, top - 150, 128, p, 7))
    return "".join(o)


def svg(option: str = "1", kind: str = "welcome", mode: str = "dark") -> str:
    p = P[mode]
    w, h = SIZES.get(kind, (1920, 1080))
    defs = ('<linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="1000" y1="0" x2="1920" y2="0">'
            '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.08"/></linearGradient>'
            f'<mask id="fm" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="url(#fade)"/></mask>')
    if str(option) == "3":
        x0, x1 = (300, 1920) if kind == "banner" else (260, 1660)
        defs += _temper_grad(p, mode, x0, x1)
        defs += (f'<linearGradient id="front" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{p["raw"]}" stop-opacity="0"/>'
                 f'<stop offset="1" stop-color="{p["raw"]}" stop-opacity="1"/></linearGradient>')
    body = {"1": o1, "2": o2, "3": o3}[str(option)](kind, mode, p, w, h)
    return _head(w, h, p, defs) + body + "</svg>"
