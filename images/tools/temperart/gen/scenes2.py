"""Timed screen savers (ART-9.1, second round): each scene is a short real process on a loop, written as a script.

A cycle is: the drawing is built line by line (DRAW_S seconds), the liquids appear (LEAD), the process runs (its own
length, in seconds, as the owner described it), then the screen fades and the cycle starts again by redrawing.
svg(scene, mode, t): with no t, one animated SMIL SVG whose root carries data-dur; with t (seconds into the cycle, or
"mid") one still frame. Greys and one cool blue only: no red, amber or green.

Scenes: feed-hex (SS-01), cip (SS-02), reactor (SS-03), filling (SS-04).
"""

from __future__ import annotations

import math

from .scenes import (PAL, STYLE, W, H, El, agitator, bottle, circle_d, hex_st, pipe, plen, pump, spray_ball, valve, vessel)

THIRD_PARTY: list = []
DRAW_S, LEAD, FADE = 24.0, 2.0, 3.0
P0 = DRAW_S + LEAD


# ---------------------------------------------------------------- tracks
def at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1]
    for (a, va), (b, vb) in zip(tr, tr[1:]):
        if t <= b:
            return va if b == a else va + (vb - va) * (t - a) / (b - a)
    return tr[-1][1]


def at_d(tr, t):
    cur = tr[0][1]
    for a, v in tr:
        if a <= t:
            cur = v
    return cur


def _kv(tr, D, fmt):
    pts = [[min(max(a, 0.0), D), v] for a, v in sorted(tr, key=lambda q: q[0])]
    if pts[0][0] > 0:
        pts.insert(0, [0.0, pts[0][1]])
    if pts[-1][0] < D:
        pts.append([D, pts[-1][1]])
    prev, kts = None, []
    for a, _ in pts:
        a = a if prev is None else max(a, prev + 1e-4)
        kts.append(min(a / D, 1.0))
        prev = a
    kts[0] = 0.0
    kts[-1] = 1.0
    return ";".join(fmt(v) for _, v in pts), ";".join(f"{k:.5f}" for k in kts)


def _anim(attr, tr, D, fmt=lambda v: f"{v:.2f}", kind="animate", extra=""):
    vals, kts = _kv(tr, D, fmt)
    if kind == "animate":
        return f'<animate attributeName="{attr}" dur="{D:.2f}s" repeatCount="indefinite" values="{vals}" keyTimes="{kts}"{extra}/>'
    return f'<animateTransform attributeName="transform" type="{kind}" dur="{D:.2f}s" repeatCount="indefinite" values="{vals}" keyTimes="{kts}"/>'


def _shift(tr):
    return [(P0 + a, v) for a, v in tr]


def _flow_track(wins):
    pts = []
    for a, b in wins:
        pts += [(P0 + a - 0.3, 0.0), (P0 + a, 0.85), (P0 + b, 0.85), (P0 + b + 0.3, 0.0)]
    pts.sort(key=lambda q: q[0])
    return [(0.0, 0.0)] + pts


# ---------------------------------------------------------------- shared parts
def gauge(x, y, tx, ty, track) -> list[El]:
    return [El(f"M{x} {y + 22} L{tx} {ty}", "detail", 0.3), El(circle_d(x, y, 22), "detail", 0.5),
            El(circle_d(x, y, 3), "detail", 0.1), El(f"M{x} {y} V{y - 17}", "detail", 0.15, rot=(x, y, track))]


def blades(x, ys, on, off, proc) -> list[El]:
    out = []
    for k, by in enumerate(ys):
        tr, t = [], 0.0
        while t <= proc + 0.01:
            s = 0.15 + 0.85 * abs(math.cos(math.pi * (t - on) / 1.2 + k * 1.1)) if on <= t <= off else 1.0
            tr.append((t, f"M{x - 52 * s:.1f} {by} H{x + 52 * s:.1f}"))
            t += 0.2
        out.append(El(f"M{x - 52} {by} H{x + 52}", "detail", 0.6, dtrack=tr))
    return out


def _fw(els, wins):
    for e in els:
        if e.flow and e.fw is None:
            e.fw = list(wins)
    return els


def _lvl(group, track):
    group[-1].track = track
    return group


# ---------------------------------------------------------------- SS-01
def feed_hex():
    T = 15.0
    e: list[El] = [El("M100 940 H1820", "detail", 1.4)]
    e += _lvl(vessel(180, 380, 240, 500, level=0.88, top=70, bottom=50), [(-2, 0), (-1, 0.88), (0, 0.88), (T, 0)])
    e += [pipe([(420, 800), (574, 800)]), valve(470, 800)] + pump(620, 800)
    e += [pipe([(620, 710), (620, 640), (840, 640)]), valve(620, 680, True)]
    e += hex_st(860, 580, 400, 120)
    e += [pipe([(1284, 640), (1390, 640), (1390, 500), (1480, 500)]), valve(1340, 640)]
    e += _lvl(vessel(1480, 250, 280, 640, level=0.88, top=80, bottom=130, cone=True, legs=False), [(0, 0), (T, 0.88)])
    shaft_on = (0.328 / 0.88) * T
    e += [El("M1586 196 H1654 V250 H1586 Z", "vessel", 0.8), El("M1620 250 V720", "detail", 0.9)]
    e += blades(1620, [650, 710], shaft_on, T + 4, T + 4)
    e += [El("M1520 790 V940 M1720 790 V940", "detail", 0.6)]
    e += [pipe([(932, 536), (932, 470), (800, 470)]), pipe([(1188, 744), (1188, 820), (1310, 820)])]
    e += gauge(760, 590, 760, 640, [(0, 25), (T + 4, 25)]) + gauge(1390, 560, 1390, 640, [(0, 25), (T, -50), (T + 4, -50)])
    return _fw(e, [(0, T)]), T + 4


# ---------------------------------------------------------------- SS-02
def cip():
    A, B = 15.0, 30.0
    e: list[El] = [El("M40 960 H1820", "detail", 1.4)]
    for i, x in enumerate((140, 270, 400)):
        lv = (0.7, 0.85, 0.78)[i]
        e += _lvl(vessel(x, 120, 100, 190, level=lv, top=30, bottom=30, legs=False), [(-2, 0), (-1, lv), (0, lv), (A, 0)])
        e += [pipe([(x + 50, 310), (x + 50, 400)]), valve(x + 50, 350, True)]
    e += [pipe([(190, 400), (190, 430), (540, 430)]), pipe([(320, 400), (320, 430)]), pipe([(450, 400), (450, 430)])]
    e += pump(610, 430, inline=True)
    e += [pipe([(696, 430), (780, 430), (780, 250), (1250, 250), (1250, 400)])]
    ball = spray_ball(1250, 440)
    ball[0].flow = True
    e += ball
    e += _lvl(vessel(1090, 310, 320, 560, level=0.62, top=70, bottom=100, cone=True, legs=False), [(0, 0), (A, 0.62), (B, 0)])
    e += [El("M1120 790 V960 M1380 790 V960", "detail", 0.6)]
    top = _fw(list(e), [(0, A)])
    low: list[El] = [pipe([(1250, 810), (1250, 880), (1010, 880)]), valve(1250, 850, True)]
    low += pump(920, 880, inline=True)
    low += [pipe([(834, 880), (330, 880)])]
    low = _fw(low, [(A, B)])
    e2 = top + low
    e2 += _lvl(vessel(140, 640, 190, 300, level=0.8, top=50, bottom=50, legs=False), [(0, 0), (A, 0), (A + 10, 0.8)])
    over = pipe([(140, 700), (80, 700), (80, 944)], r=14)
    over.fw = [(A + 10, B)]
    e2 += [over, El("M50 946 H110 M60 946 V960 M80 946 V960 M100 946 V960", "detail", 0.4)]
    return e2, B + 3


# ---------------------------------------------------------------- SS-03
def reactor():
    t_ov, t_p2, t_p1off, t_end = 7.0, 14.3, 20.0, 24.7
    e: list[El] = [El("M100 960 H1820", "detail", 1.4)]
    e += _lvl(vessel(120, 90, 300, 380, level=0.85, top=50, bottom=60, legs=False),
              [(-1.6, 0), (-1.5, 0.85), (0, 0.85), (t_p2, 0.50), (t_p1off, 0.58), (t_end, 0.85)])
    e += _lvl(vessel(760, 260, 400, 540, level=0.42, top=90, bottom=90, legs=False),
              [(0, 0), (t_ov, 0.30), (t_p2, 0.42), (t_p1off, 0.30), (t_end, 0)])
    e += agitator(960, 260, 700, [560, 690])
    e += [El("M740 780 V960 M1180 780 V960", "detail", 0.6)]
    p1: list[El] = [pipe([(270, 470), (270, 560), (474, 560)]), valve(340, 560)] + pump(560, 560, inline=True)
    p1 += [pipe([(646, 560), (700, 560), (700, 170), (850, 170), (850, 270)])]
    e += _fw(p1, [(0, t_p1off)])
    ov: list[El] = [pipe([(1160, 638), (1236, 638)]), valve(1198, 638)]
    ov += hex_st(1260, 588, 300, 100)
    ov += [pipe([(1584, 638), (1700, 638), (1700, 700)])]
    e += _fw(ov, [(t_ov, t_p1off)])
    e += _lvl(vessel(1590, 700, 220, 240, level=0.8, top=40, bottom=40, legs=False), [(0, 0), (t_ov, 0), (t_p2, 0.45), (t_p1off, 0.8)])
    p2: list[El] = [pipe([(960, 800), (960, 880), (646, 880)]), valve(960, 850, True)] + pump(560, 880, inline=True)
    p2 += [pipe([(474, 880), (60, 880), (60, 50), (270, 50), (270, 90)])]
    e += _fw(p2, [(t_p2, t_end)])
    return e, 28.0


# ---------------------------------------------------------------- SS-04
PER, FILL0, FILL1, MV0, MV1 = 8.5, 0.5, 5.5, 6.3, 8.5
NMOVES = 7


def _move(k):
    return PER * k + MV0, PER * k + MV1


def filling():
    e: list[El] = [El("M100 880 H1820", "detail", 1.0), El("M100 800 H1820 V850 H100 Z", "vessel", 2.4)]
    for x in range(160, 1800, 160):
        e.append(El(circle_d(x, 825, 9), "detail", 0.18))
    e += [El("M300 850 V880 M960 850 V880 M1620 850 V880", "detail", 0.4)]
    e += _lvl(vessel(140, 120, 240, 290, level=0.8, top=50, bottom=80, cone=True, legs=False), [(-2, 0), (-1, 0.8)])
    feed = pipe([(260, 410), (260, 470), (820, 470), (820, 510)])
    feed.fw = [(0, 60)]
    e.append(feed)
    e += [El("M590 510 H1050 V560 H590 Z", "vessel", 1.2)]
    noz = []
    for nx in (670, 820, 970):
        e.append(El(f"M{nx} 560 V620 L{nx - 10} 640 H{nx + 10} L{nx} 620", "detail", 0.5))
        s = El(f"M{nx} 650 V700", "detail", 0.1, flow=True)
        s.fw = [(PER * c + FILL0, PER * c + FILL1) for c in range(NMOVES)]
        noz.append(s)
    e += [El("M1070 470 H1470 V560 H1070 Z", "vessel", 1.2), El("M1270 470 V420 M1240 420 H1300", "detail", 0.8)]
    for hx in (1120, 1270, 1420):
        ty = []
        for c in range(1, NMOVES):
            b0 = PER * c + 3.4
            ty += [(b0, 0), (b0 + 0.5, 45), (b0 + 1.0, 45), (b0 + 1.5, 0)]
        e.append(El(f"M{hx} 560 V610 M{hx - 18} 610 H{hx + 18}", "detail", 0.5, ty=[(0, 0)] + ty))
    e += noz
    for b in range(8):
        for i in range(3):
            x = 670 + 150 * i
            dx = [(0, -450.0 * b)]
            for k in range(NMOVES):
                m0, m1 = _move(k)
                dx += [(m0, 450.0 * (k - b)), (m1, 450.0 * (k + 1 - b))]
            op: list | None = None
            if b >= 2 or b + 1 <= NMOVES - 1:
                op = [(0, 0.0 if b >= 2 else 1.0)]
                if b >= 2:
                    s0 = _move(b - 2)[0]
                    op += [(s0 - 0.01, 0.0), (s0 + 0.6, 1.0)]
                if b + 1 <= NMOVES - 1:
                    m0, m1 = _move(b + 1)
                    op += [(m0, 1.0), (m1, 0.0)]
            parts = bottle(x, 800, 0.0)
            for pe in parts:
                pe.tx, pe.op, pe.appear = dx, op, b >= 2
            body_d = parts[0].d
            lv = El("", "fluid", 0, False, clip=body_d, rect=(x - 30, 710, 60, 90), level=0.8,
                    track=[(0, 0), (PER * b + FILL0, 0), (PER * b + FILL1, 0.8)], tx=dx, op=op, appear=True)
            e += parts + [lv]
            if b + 1 <= NMOVES - 1:
                tc = PER * (b + 1) + 3.9
                cop = [(0, 0.0), (tc, 0.0), (tc + 0.4, 1.0)]
                cop += [(_move(b + 1)[0], 1.0), (_move(b + 1)[1], 0.0)]
                e.append(El(f"M{x - 16} 662 H{x + 16} V672 H{x - 16} Z", "detail", 0.1, tx=dx, op=cop, appear=True))
    return _fw(e, []), 60.0


SC2 = {"feed-hex": feed_hex, "cip": cip, "reactor": reactor, "filling": filling}
NAMES = {"feed-hex": "Feed tank, pump and heat exchanger into a fermenter", "cip": "Clean-in-place circuit",
         "reactor": "Transfer and overflow circuit", "filling": "Bottle filling line"}


# ---------------------------------------------------------------- renderer
def _wrap(e: El, inner: str, D: float, T) -> str:
    """Wrap one element's markup with its translate, opacity and rotate tracks."""
    g_attr, g_anim = "", ""
    if e.tx or e.ty:
        tx = e.tx or [(0, 0.0)]
        ty = e.ty or [(0, 0.0)]
        times = sorted({a for a, _ in tx} | {a for a, _ in ty})
        tr = [(P0 + a, (at(tx, a), at(ty, a))) for a in times]
        if T is None:
            g_anim += _anim("transform", tr, D, lambda v: f"{v[0]:.1f} {v[1]:.1f}", "translate")
        else:
            v = at([(a, v[0]) for a, v in tr], T), at([(a, v[1]) for a, v in tr], T)
            g_attr += f' transform="translate({v[0]:.1f} {v[1]:.1f})"'
    if e.op:
        tr = _shift(e.op)
        if T is None:
            g_anim += _anim("opacity", tr, D, lambda v: f"{v:.2f}")
        else:
            g_attr += f' opacity="{at(tr, T):.2f}"'
    if e.rot:
        cx, cy, rtr = e.rot
        tr = _shift(rtr)
        if T is None:
            g_anim += _anim("transform", tr, D, lambda v, cx=cx, cy=cy: f"{v:.1f} {cx} {cy}", "rotate")
        else:
            g_attr += f' transform="rotate({at(tr, T):.1f} {cx} {cy})"'
    return f"<g{g_attr}>{inner}{g_anim}</g>" if (g_attr or g_anim) else inner


def svg(scene: str = "feed-hex", mode: str = "dark", t: str = "") -> str:
    p = PAL[mode]
    els, proc = SC2[scene]()
    D = P0 + proc + FADE
    T = None if t == "" else (P0 + proc * 0.5 if t == "mid" else float(t))
    drawn = [e for e in els if e.layer != "fluid" and not e.appear]
    tot = sum(max(e.weight, 0.15) for e in drawn)
    span, cur = DRAW_S - 1.0, 0.4
    times = {}
    for e in drawn:
        w = max(e.weight, 0.15) / tot * span
        times[id(e)] = (cur, cur + w)
        cur += w
    body, defs, flows = [], [], []
    for i, e in enumerate(els):
        if e.layer == "fluid":
            x, y, w, h = e.rect
            ybot = y + h
            tr = _shift(e.track) if e.track else [(0, e.level)]
            defs.append(f'<clipPath id="c{i}"><path d="{e.clip}"/></clipPath>')
            col = f'fill="{p["blue"]}" fill-opacity="0.45"'
            if T is None:
                rect = (f'<rect x="{x}" y="{y}" width="{w}" height="0" {col}>'
                        + _anim("y", [(a, ybot - h * v) for a, v in tr], D, lambda v: f"{v:.1f}")
                        + _anim("height", [(a, h * v) for a, v in tr], D, lambda v: f"{v:.1f}") + "</rect>")
                inner = f'<g clip-path="url(#c{i})">{rect}</g>'
            else:
                hh = h * at(tr, T)
                inner = f'<g clip-path="url(#c{i})"><rect x="{x}" y="{ybot - hh:.1f}" width="{w}" height="{hh:.1f}" {col}/></g>' if hh > 0.5 else ""
            if inner:
                body.append(_wrap(e, inner, D, T))
            continue
        sw, op = STYLE.get(e.layer, (2.5, 0.6))
        L = plen(e.d)
        base = f'fill="none" stroke="{p["ink"]}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linejoin="round" stroke-linecap="round"'
        d_now = e.d if (e.dtrack is None or T is None) else at_d(_shift(e.dtrack), T)
        if e.appear:
            path = f'<path d="{d_now}" {base}>' if T is None else f'<path d="{d_now}" {base}/>'
            if T is None:
                path += (_anim("d", _shift(e.dtrack), D, lambda v: v) if e.dtrack else "") + "</path>"
        else:
            s, f = times[id(e)]
            attrs = f'd="{d_now}" {base} stroke-dasharray="{L:.1f} {L:.1f}"'
            if T is None:
                path = (f'<path {attrs} stroke-dashoffset="{L:.1f}"><animate attributeName="stroke-dashoffset" dur="{D:.2f}s" repeatCount="indefinite" '
                        f'values="{L:.1f};{L:.1f};0;0" keyTimes="0;{s / D:.5f};{f / D:.5f};1"/>'
                        + (_anim("d", _shift(e.dtrack), D, lambda v: v) if e.dtrack else "") + "</path>")
            else:
                k = min(1, max(0, (T - s) / (f - s)))
                path = f'<path {attrs} stroke-dashoffset="{L * (1 - k):.1f}"/>' if k > 0 else ""
        if path:
            body.append(_wrap(e, path, D, T))
        if e.flow and e.fw:
            ft = _flow_track(e.fw)
            fp = (f'<path d="{e.d}" fill="none" stroke="{p["flow"]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="6 30"')
            if T is None:
                flows.append(f'<g opacity="0">{fp}><animate attributeName="stroke-dashoffset" from="0" to="-72" dur="4s" repeatCount="indefinite"/></path>'
                             + _anim("opacity", ft, D) + "</g>")
            else:
                a = at(ft, T)
                if a > 0.05:
                    flows.append(f'<g opacity="{a:.2f}">{fp}/></g>')
    grad = f'<radialGradient id="bg" cx="0.5" cy="0.5" r="0.8"><stop offset="0" stop-color="{p["bg0"]}"/><stop offset="1" stop-color="{p["bg1"]}"/></radialGradient>'
    inner = "".join(body) + "".join(flows)
    if T is None:
        inner = f'<g>{inner}' + _anim("opacity", [(0, 1.0), (P0 + proc, 1.0), (D - 0.3, 0.0), (D, 0.0)], D) + "</g>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" data-dur="{D:.1f}"><defs>{grad}{"".join(defs)}</defs>'
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{inner}</svg>')
