"""Boot progress options (ART-3.2), arena set 2: three ideas, each a still and a short seamless loop.

svg(option, mode, width, height, loop, t, p). The mark sits exactly where the approved splash (ART-3.1) puts it,
22% of the short side and centred, so the change from splash to progress does not move it. The indicator sits
under the mark and scales with the short side, so 16:9 and 4:3 screens get the same composition.

option 1, twin traces: a long stepped trace in the mark's language. The ink trace (when it happened) draws ahead,
  the accent trace (when the system knew) follows a little behind, as in the mark.
option 2, settling pen: the damped trace of the approved Forge icon, drawn by a pen dot like a chart recorder;
  the swing dies away as the boot settles into steady state.
option 3, core and layers: a core slab and four layers above it, placed one by one, as the read-only core and
  its signed role layers are mounted at boot.

loop=0 is a still at progress p (default 0.6). loop=1 adds SMIL: draw, hold, fade, restart, under 6 s, with the
first and last frame the same. Its static attributes are the p=0.6 still, so a viewer without SMIL shows the
still. t (seconds) gives one frame of the loop as a still, for review. No text, no status colours.
"""

from __future__ import annotations

import math

from . import marks

THIRD_PARTY: list = []
PAL = {
    "dark": dict(bg="#20262c", track="#39424b", ink="#dde2e7", acc="#e2c58c", line="#e2c58c", blue="#4f7fb5",
                 temper=("#e8d19e", "#c0894d", "#7b5d8e", "#4f7fb5")),
    "light": dict(bg="#e3e7ea", track="#c2cbd1", ink="#2d3842", acc="#a8895f", line="#7d6038", blue="#3b6ea5",
                  temper=("#7d6038", "#7d6038", "#7d6038", "#7d6038")),
}
DUR = {"1": 5.6, "2": 5.8, "3": 5.6}


# ---------- keyframe helpers: one timeline feeds both the SMIL and the review stills ----------

def _interp(pts, t: float) -> float:
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t <= b:
            return va if b == a else va + (vb - va) * (t - a) / (b - a)
    return pts[-1][1]


def _anim(attr: str, pts, D: float, fmt=lambda v: f"{v:.2f}") -> str:
    assert abs(pts[0][0]) < 1e-9 and abs(pts[-1][0] - D) < 1e-9, "a track must cover the whole loop"
    assert abs(pts[0][1] - pts[-1][1]) < 1e-6, "first and last frame must match"
    kts, prev = [], -1.0
    for a, _ in pts:
        a = max(a, prev + 1e-3)
        kts.append(min(a / D, 1.0))
        prev = a
    kts[0], kts[-1] = 0.0, 1.0
    return (f'<animate attributeName="{attr}" dur="{D}s" repeatCount="indefinite" calcMode="linear" '
            f'values="{";".join(fmt(v) for _, v in pts)}" keyTimes="{";".join(f"{k:.4f}" for k in kts)}"/>')


def _ramp(t0: float, t1: float, D: float, fade0: float, fade1: float, n: int = 1):
    """Progress 0 to 1 from t0 to t1, held, then reset to 0 while invisible (after the fade). n>1 samples the ramp."""
    pts = [(0.0, 0.0), (t0, 0.0)]
    pts += [(t0 + (t1 - t0) * i / n, i / n) for i in range(1, n + 1)]
    pts += [(fade1 + 0.02, 1.0), (fade1 + 0.03, 0.0), (D, 0.0)]
    return pts


def _fade(D: float, fade0: float, fade1: float):
    return [(0.0, 1.0), (fade0, 1.0), (fade1, 0.0), (fade1 + 0.05, 0.0), (fade1 + 0.06, 1.0), (D, 1.0)]


def _mark(w: float, h: float, mode: str) -> str:
    size = min(w, h) * 0.22
    c = marks.MODES[mode]
    return (f'<g transform="translate({(w - size) / 2:.2f} {(h - size) / 2:.2f}) scale({size / 64:.4f})">'
            f'{marks._shapes(4, c["main"], c["accent"])}</g>')


def _stroke(d: str, col: str, sw: float, extra: str = "", inner: str = "") -> str:
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" '
            f'stroke-linejoin="round"{extra}>{inner}</path>')


# ---------- option 1: twin stepped traces ----------

def _steps(x0: float, y0: float, L: float, rise: float, n: int = 4) -> tuple[str, float]:
    """A staircase of n rises across L, flat runs between: the mark's step, repeated."""
    run = L / (n + 1)
    d, x, y = f"M{x0:.1f} {y0:.1f}", x0, y0
    for _ in range(n):
        x += run
        d += f" H{x:.1f}"
        y -= rise
        d += f" V{y:.1f}"
    d += f" H{x0 + L:.1f}"
    return d, L + n * rise


def opt1(w, h, p, prog, loop, t, D) -> str:
    s = min(w, h)
    L, sw = 0.52 * s, 0.0085 * s
    rise, dy, dx = 0.016 * s, 0.040 * s, 0.022 * s
    x0, y0 = (w - L - dx) / 2, h / 2 + 0.235 * s
    d1, len1 = _steps(x0, y0, L, rise)
    d2, len2 = _steps(x0 + dx, y0 + dy, L, rise)
    lag = 0.10
    out = [_stroke(d1, p["track"], sw), _stroke(d2, p["track"], sw)]

    def dash(length: float, f: float) -> float:
        return (length + 2 * sw) * (1 - f)

    r1 = _ramp(0.25, 3.65, D, 4.5, 5.3)
    r2 = _ramp(0.59, 4.0, D, 4.5, 5.3)
    if t is not None:
        f1, f2, op = _interp(r1, t), _interp(r2, t), _interp(_fade(D, 4.5, 5.3), t)
    else:
        f1, f2, op = prog, max(0.0, prog - lag), 1.0
    a1 = a2 = ao = ""
    if loop:
        a1 = _anim("stroke-dashoffset", [(a, dash(len1, v)) for a, v in r1], D)
        a2 = _anim("stroke-dashoffset", [(a, dash(len2, v)) for a, v in r2], D)
        ao = _anim("opacity", _fade(D, 4.5, 5.3), D)
    out.append(f'<g opacity="{op:.3f}">{ao}')
    out.append(_stroke(d1, p["ink"], sw, f' stroke-dasharray="{len1:.1f} {len1 + 4 * sw:.1f}" stroke-dashoffset="{dash(len1, f1):.2f}"', a1))
    out.append(_stroke(d2, p["acc"], sw, f' stroke-dasharray="{len2:.1f} {len2 + 4 * sw:.1f}" stroke-dashoffset="{dash(len2, f2):.2f}"', a2))
    out.append("</g>")
    return "".join(out)


# ---------- option 2: settling pen ----------

def _settle(x0: float, L: float, yc: float, amp: float, n: int = 220):
    """The Forge icon's trace (18 units, w 0.82, k 0.17), stretched to L: 2.35 swings, the last about 5% of the first."""
    W, K = 0.82 * 18, 0.17 * 18
    pts = [(x0 + L * i / n, yc - amp * math.exp(-K * i / n) * math.cos(W * i / n)) for i in range(n + 1)]
    arc = [0.0]
    for a, b in zip(pts, pts[1:]):
        arc.append(arc[-1] + math.dist(a, b))
    return pts, arc


def _at(pts, arc, f: float):
    """Point and arc length at x fraction f."""
    n = len(pts) - 1
    u = max(0.0, min(1.0, f)) * n
    i = min(int(u), n - 1)
    r = u - i
    x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r
    y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r
    return x, y, arc[i] + (arc[i + 1] - arc[i]) * r


def opt2(w, h, p, prog, loop, t, D) -> str:
    s = min(w, h)
    L, sw, amp = 0.56 * s, 0.0055 * s, 0.050 * s
    x0, yc = (w - L) / 2, h / 2 + 0.245 * s
    pts, arc = _settle(x0, L, yc, amp)
    total = arc[-1]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    rpen = 1.9 * sw
    T0, T1, F0, F1 = 0.3, 4.2, 4.8, 5.5
    ramp = _ramp(T0, T1, D, F0, F1, n=48)
    if t is not None:
        f, op = _interp(ramp, t), _interp(_fade(D, F0, F1), t)
    else:
        f, op = prog, 1.0
    px, py, a = _at(pts, arc, f)

    def dash(av: float) -> float:
        return total + 2 * sw - av * (total + 2 * sw) / total

    a_d = a_x = a_y = a_o = ""
    if loop:
        a_d = _anim("stroke-dashoffset", [(tt, dash(_at(pts, arc, v)[2])) for tt, v in ramp], D)
        a_x = _anim("cx", [(tt, _at(pts, arc, v)[0]) for tt, v in ramp], D)
        a_y = _anim("cy", [(tt, _at(pts, arc, v)[1]) for tt, v in ramp], D)
        a_o = _anim("opacity", _fade(D, F0, F1), D)
    out = [_stroke(d, p["track"], sw * 0.7),
           f'<g opacity="{op:.3f}">{a_o}',
           _stroke(d, p["line"], sw, f' stroke-dasharray="{total:.1f} {total + 4 * sw:.1f}" stroke-dashoffset="{dash(a):.2f}"', a_d),
           f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rpen:.2f}" fill="{p["ink"]}">{a_x}{a_y}</circle>',
           "</g>"]
    return "".join(out)


# ---------- option 3: core and layers ----------

def opt3(w, h, p, prog, loop, t, D) -> str:
    s = min(w, h)
    L = 0.46 * s
    core_h, lay_h, gap = 0.020 * s, 0.0095 * s, 0.0085 * s
    step = 0.016 * s                      # each layer shifted right, as the mark's accent is
    base = h / 2 + 0.285 * s              # bottom of the core
    x0 = (w - L - 4 * step) / 2
    units = []                            # (x, y, width, height, colour)
    units.append((x0, base - core_h, L, core_h, p["ink"]))
    y = base - core_h
    for i in range(4):
        y -= gap + lay_h
        units.append((x0 + (i + 1) * step, y, L, lay_h, p["temper"][i]))
    drop = 0.014 * s
    starts = [0.3 + 0.75 * i for i in range(5)]
    F0, F1 = 4.6, 5.35
    out = []
    for x, y, ww, hh, _ in units:
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{hh / 2:.1f}" fill="{p["track"]}" fill-opacity="0.55"/>')
    lit = round(prog * 5)
    for k, ((x, y, ww, hh, col), t0) in enumerate(zip(units, starts)):
        opk = [(0.0, 0.0), (t0, 0.0), (t0 + 0.4, 1.0), (F0, 1.0), (F1, 0.0), (D, 0.0)]
        dyk = [(0.0, -drop), (t0, -drop), (t0 + 0.4, 0.0), (F1 + 0.02, 0.0), (F1 + 0.03, -drop), (D, -drop)]
        if t is not None:
            o, dy = _interp(opk, t), _interp(dyk, t)
        else:
            o, dy = (1.0 if k < lit else 0.0), 0.0
        anims = ""
        if loop:
            anims = (_anim("opacity", opk, D) +
                     _anim("y", [(a, y + v) for a, v in dyk], D, lambda v: f"{v:.1f}"))
        out.append(f'<rect x="{x:.1f}" y="{y + dy:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{hh / 2:.1f}" fill="{col}" opacity="{o:.3f}">{anims}</rect>')
    return "".join(out)


def svg(option: str = "1", mode: str = "dark", width: str = "1920", height: str = "1080",
        loop: str = "0", t: str = "", p: str = "0.6") -> str:
    w, h = int(width), int(height)
    pal = PAL[mode]
    D = DUR[str(option)]
    tt = float(t) if t != "" else None
    is_loop = loop == "1" and tt is None
    body = {"1": opt1, "2": opt2, "3": opt3}[str(option)](w, h, pal, float(p), is_loop, tt, D)
    dur = f' data-dur="{D}"' if is_loop else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{dur}>'
            f'<rect width="{w}" height="{h}" fill="{pal["bg"]}"/>{_mark(w, h, mode)}{body}</svg>')
