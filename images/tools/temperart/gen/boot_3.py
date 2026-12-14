"""Boot progress options (ART-3.2), arena set 3: rail, second trace and recipe chart, each in dark and light.

svg(option, mode, kind, width, height, t)
  option  1 rail: the approved splash mark, and under it one hairline rail. Still: filled to 60 %.
            Loop: a short soft glider crosses the rail and leaves, 4 s.
          2 second trace: the mark is the progress bar. Its upper trace stays; the lower (accent) trace is a faint
            track that fills along its own stepped path. Still: 60 % of the path. Loop: draws in, then wipes out, 5 s.
          3 recipe: a small mark over a quiet chart of a tempering recipe (hold, ramp, soak, step, soak, ramp down).
            The dashed line is the plan; the solid line is the process value following it and settling after each step.
            Still: drawn to 60 %, the rest still planned. Loop: a slow phosphor sweep brightens the trace, 6 s.
  kind    still | loop. With kind=loop and a time t in seconds the result is one static frame of the loop (for review).
No text. Greys, the brand accent and one blue only: no red, amber or green. The loop's first and last frames match.
"""

from __future__ import annotations

import math

from . import marks

THIRD_PARTY: list = []
PAL = {"dark": dict(bg="#20262c", ink="#dde2e7", acc="#e2c58c", thin="#e2c58c", track="#39424b", mute="#8c97a2", blue="#4f7fb5"),
       "light": dict(bg="#e3e7ea", ink="#2d3842", acc="#a8895f", thin="#7d6038", track="#b9c4cb", mute="#5d6c77", blue="#3b6ea5")}
TEMPER = (("0", "#e8d19e"), (".35", "#c0894d"), (".7", "#7b5d8e"), ("1", "#4f7fb5"))
DUR = {"1": 4.0, "2": 5.0, "3": 6.0}
PROGRESS = 0.6
SAMPLES = 61
MARK_PATH = "M6 22 H26 V12 H50"
ACC_PATH = "M12 48 H32 V38 H56"   # the accent trace, the mark's path moved by (6, 26)
ACC_LEN = 54.0


def _ease(u: float) -> float:
    return (1 - math.cos(math.pi * min(max(u, 0.0), 1.0))) / 2


def _anim(attr: str, fn, dur: float, fmt=lambda v: f"{v:.2f}") -> str:
    """One linear animate element sampled from fn(u), u in 0..1; fn(0) must equal fn(1) for a seamless loop."""
    us = [i / (SAMPLES - 1) for i in range(SAMPLES)]
    return (f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" calcMode="linear" '
            f'values="{";".join(fmt(fn(u)) for u in us)}" keyTimes="{";".join(f"{u:.4f}" for u in us)}"/>')


def _val(attr: str, fn, dur: float, t, fmt=lambda v: f"{v:.2f}") -> tuple[str, str]:
    """(attribute text, child animate) for a looping attribute, or a frozen frame at time t."""
    if t is None:
        return f'{attr}="{fmt(fn(0.0))}"', _anim(attr, fn, dur, fmt)
    return f'{attr}="{fmt(fn((t % dur) / dur))}"', ""


def _mark_group(w: int, h: int, size: float, cx: float, cy: float, body: str) -> str:
    return f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) scale({size / 64:.4f})">{body}</g>'


def rail(p, w, h, kind, t) -> str:
    s = min(w, h)
    size = s * 0.22
    cx, cy = w / 2, h / 2
    mark = _mark_group(w, h, size, cx, cy, marks._shapes(4, p["ink"], p["acc"]))
    rw, rh = size * 1.5, max(3.0, size * 0.022)
    x0, y = cx - rw / 2, cy + size * 0.72
    clip = f'<clipPath id="rc"><rect x="{x0:.2f}" y="{y - rh / 2:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{rh / 2:.2f}"/></clipPath>'
    track = f'<rect x="{x0:.2f}" y="{y - rh / 2:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{rh / 2:.2f}" fill="{p["track"]}"/>'
    if kind == "still":
        fw = rw * PROGRESS
        fill = f'<rect x="{x0:.2f}" y="{y - rh / 2:.2f}" width="{fw:.2f}" height="{rh:.2f}" rx="{rh / 2:.2f}" fill="{p["thin"]}"/>'
        return f"<defs>{clip}</defs>{mark}{track}{fill}"
    gw = rw * 0.34
    grad = (f'<linearGradient id="gl" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{p["thin"]}" stop-opacity="0"/>'
            f'<stop offset=".75" stop-color="{p["thin"]}" stop-opacity=".85"/><stop offset="1" stop-color="{p["thin"]}" stop-opacity="1"/></linearGradient>')
    a, anim = _val("x", lambda u: x0 - gw + (rw + gw) * _ease(u), DUR["1"], t)
    glider = f'<rect {a} y="{y - rh / 2:.2f}" width="{gw:.2f}" height="{rh:.2f}" fill="url(#gl)">{anim}</rect>'
    return f'<defs>{clip}{grad}</defs>{mark}{track}<g clip-path="url(#rc)">{glider}</g>'


def second_trace(p, w, h, kind, t) -> str:
    s = min(w, h)
    size = s * 0.22
    cx, cy = w / 2, h / 2
    st = 'fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="7"'
    upper = f'<path d="{MARK_PATH}" {st} stroke="{p["ink"]}"/>'
    track = f'<path d="{ACC_PATH}" {st} stroke="{p["acc"]}" stroke-opacity="{0.22 if p["bg"] == "#20262c" else 0.3}"/>'
    L = ACC_LEN
    if kind == "still":
        fill = f'<path d="{ACC_PATH}" {st} stroke="{p["acc"]}" stroke-dasharray="{L * PROGRESS:.2f} {2 * L:.2f}"/>'
    else:
        def off(u: float) -> float:
            # 0..0.5 draws in (L+1 to 0), 0.5..1 wipes out from the tail (0 to -(L+1)); both ends invisible.
            return (L + 1) * (1 - _ease(u * 2)) if u <= 0.5 else -(L + 1) * _ease(u * 2 - 1)
        a, anim = _val("stroke-dashoffset", off, DUR["2"], t)
        fill = f'<path d="{ACC_PATH}" {st} stroke="{p["acc"]}" stroke-dasharray="{L:.2f} {L + 2:.2f}" {a}>{anim}</path>'
    return _mark_group(w, h, size, cx, cy, upper + track + fill)


def _setpoint(x: float) -> float:
    """The recipe, as a level 0..1 over the chart width 0..1."""
    if x < 0.06:
        return 0.12
    if x < 0.24:
        return 0.12 + (0.50 - 0.12) * (x - 0.06) / 0.18
    if x < 0.38:
        return 0.50
    if x < 0.62:
        return 0.84
    if x < 0.80:
        return 0.64
    if x < 0.96:
        return 0.64 + (0.20 - 0.64) * (x - 0.80) / 0.16
    return 0.20


def _response(n: int = 1200) -> list[float]:
    """A second-order process following the recipe: lags on ramps, overshoots a little and settles after steps."""
    zeta, wn = 0.42, 2 * math.pi / 0.085
    x, v, dt, out = _setpoint(0.0), 0.0, 1.0 / n, []
    for i in range(n + 1):
        out.append(x)
        sp = _setpoint(i * dt)
        for _ in range(8):
            a = wn * wn * (sp - x) - 2 * zeta * wn * v
            v += a * dt / 8
            x += v * dt / 8
    return out


RESP = _response()


def recipe(p, w, h, kind, t) -> str:
    s = min(w, h)
    msize = s * 0.12
    cx = w / 2
    mark = _mark_group(w, h, msize, cx, h * 0.335, marks._shapes(4, p["ink"], p["acc"]))
    cw = min(w * 0.62, h * 1.5)
    x0, x1 = cx - cw / 2, cx + cw / 2
    yt, yb = h * 0.47, h * 0.73
    pad = (yb - yt) * 0.08

    def X(f: float) -> float:
        return x0 + cw * f

    def Y(level: float) -> float:
        return yb - pad - (yb - yt - 2 * pad) * level

    hair = max(1.0, s / 900)
    out = []
    for k in range(5):
        yy = yt + (yb - yt) * k / 4
        out.append(f'<line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{p["track"]}" stroke-width="{hair * (1.6 if k == 4 else 1):.2f}"/>')
    sp_pts = []
    for i in range(0, 401):
        f = i / 400
        sp_pts.append(f"{X(f):.1f} {Y(_setpoint(f)):.1f}")
    dash = f"{s * 0.008:.1f} {s * 0.008:.1f}"
    out.append(f'<path d="M{" L".join(sp_pts)}" fill="none" stroke="{p["mute"]}" stroke-width="{hair * 1.5:.2f}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
    dark = p["bg"] == "#20262c"
    tw = max(2.5, s * 0.0065)
    defs = []
    if dark:
        defs.append(f'<linearGradient id="tg" gradientUnits="userSpaceOnUse" x1="0" y1="{Y(0):.1f}" x2="0" y2="{Y(1):.1f}">'
                    + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in TEMPER) + "</linearGradient>")
        paint = "url(#tg)"
    else:
        paint = p["thin"]
    n = len(RESP) - 1

    def trace(upto: float) -> str:
        m = int(n * upto)
        pts = [f"{X(i / n):.1f} {Y(RESP[i]):.1f}" for i in range(0, m + 1, 3)]
        return f'<path d="M{" L".join(pts)}" fill="none" stroke="{paint}" stroke-width="{tw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'

    if kind == "still":
        px, py = X(PROGRESS), Y(RESP[int(n * PROGRESS)])
        out.append(f'<line x1="{px:.1f}" y1="{yt:.1f}" x2="{px:.1f}" y2="{yb:.1f}" stroke="{p["mute"]}" stroke-opacity=".55" stroke-width="{hair:.2f}"/>')
        out.append(trace(PROGRESS))
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{tw * 1.5:.2f}" fill="{p["ink"]}"/>')
        return f'<defs>{"".join(defs)}</defs>{mark}{"".join(out)}'
    D = DUR["3"]
    a1, an1 = _val("x1", lambda u: x0 - cw + cw * u, D, t)
    a2, an2 = _val("x2", lambda u: x0 + cw * u, D, t)
    defs.append(f'<linearGradient id="ph" gradientUnits="userSpaceOnUse" spreadMethod="repeat" {a1} y1="0" {a2} y2="0">'
                '<stop offset="0" stop-color="#ffffff" stop-opacity=".32"/><stop offset=".6" stop-color="#ffffff" stop-opacity=".5"/>'
                f'<stop offset="1" stop-color="#ffffff" stop-opacity="1"/>{an1}{an2}</linearGradient>')
    defs.append(f'<mask id="pm" maskUnits="userSpaceOnUse" x="{x0 - tw * 4:.1f}" y="{yt - tw * 4:.1f}" width="{cw + tw * 8:.1f}" height="{yb - yt + tw * 8:.1f}">'
                f'<rect x="{x0 - tw * 4:.1f}" y="{yt - tw * 4:.1f}" width="{cw + tw * 8:.1f}" height="{yb - yt + tw * 8:.1f}" fill="url(#ph)"/></mask>')
    out.append(f'<g mask="url(#pm)">{trace(1.0)}</g>')

    def dot_x(u):
        return X(u)

    def dot_y(u):
        return Y(RESP[min(n, int(round(n * u)))])

    def dot_op(u):
        return min(1.0, u / 0.04, (1 - u) / 0.04)

    ax, anx = _val("cx", dot_x, D, t)
    ay, any_ = _val("cy", dot_y, D, t)
    ao, ano = _val("fill-opacity", dot_op, D, t, fmt=lambda v: f"{v:.3f}")
    out.append(f'<circle {ax} {ay} r="{tw * 1.5:.2f}" fill="{p["ink"]}" {ao}>{anx}{any_}{ano}</circle>')
    return f'<defs>{"".join(defs)}</defs>{mark}{"".join(out)}'


def svg(option: str = "1", mode: str = "dark", kind: str = "still", width: str = "1920", height: str = "1080", t: str = "") -> str:
    w, h = int(width), int(height)
    p = PAL[mode]
    tt = float(t) if t != "" else None
    body = {"1": rail, "2": second_trace, "3": recipe}[str(option)](p, w, h, kind, tt)
    extra = f' data-dur="{DUR[str(option)]:.1f}"' if kind == "loop" and tt is None else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{extra}>'
            f'<rect width="{w}" height="{h}" fill="{p["bg"]}"/>{body}</svg>')
