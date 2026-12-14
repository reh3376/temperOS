"""Boot progress options (ART-3.2), arena set 1: three ideas, each a still and a short seamless loop.

svg(opt, mode, kind, pct, width, height)
  opt  1 twin rails: two thin rails under the mark, the lower one offset right as in the mark; the lower lags the upper.
       2 the mark fills: the mark's own lower trace is drawn along its path over a dim copy of itself.
       3 tempering steps: ten short treads under the mark take the tempering colours one by one, straw to blue.
  kind still (progress at pct) or loop (indeterminate, SMIL, seamless: the first and last frames are the same).
The mark sits exactly where the approved splash (ART-3.1) puts it, so the splash can hand over without a jump.
No text, no red, amber or green.
"""

from __future__ import annotations

from . import marks

THIRD_PARTY: list = []
PAL = {"dark": dict(bg="#20262c", ink="#dde2e7", acc="#e2c58c", track="#39424b"),
       "light": dict(bg="#e3e7ea", ink="#2d3842", acc="#a8895f", track="#b9c4cb")}
# The tempering gradient. Light mode uses a darker run (bronze, accent-strong, a deep violet, the light blue) so it reads on a pale field.
RAMP = {"dark": [(0, "#e8d19e"), (0.35, "#c0894d"), (0.7, "#7b5d8e"), (1, "#4f7fb5")],
        "light": [(0, "#a8895f"), (0.35, "#7d6038"), (0.7, "#6b5283"), (1, "#3b6ea5")]}
LOWER = "M12 48 H32 V38 H56"   # the mark's lower trace, already offset (6, 26)
LOWER_LEN = 20 + 10 + 24


def _ramp(mode: str, t: float) -> str:
    stops = RAMP[mode]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if a <= t <= b:
            f = (t - a) / (b - a)
            x = [int(ca[i:i + 2], 16) for i in (1, 3, 5)]
            y = [int(cb[i:i + 2], 16) for i in (1, 3, 5)]
            return "#" + "".join(f"{round(p + (q - p) * f):02x}" for p, q in zip(x, y))
    return stops[-1][1]


def _layout(w: int, h: int):
    s = min(w, h)
    size = s * 0.22
    return s, size, (w - size) / 2, (h - size) / 2


def _mark(mx, my, size, mode, lower=True) -> str:
    c = marks.MODES[mode]
    if lower:
        inner = marks._shapes(4, c["main"], c["accent"])
    else:
        inner = (f'<path d="M6 22 H26 V12 H50" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                 f'stroke="{c["main"]}" stroke-width="7"/>')
    return f'<g transform="translate({mx:.2f} {my:.2f}) scale({size / 64:.4f})">{inner}</g>'


def opt1(w, h, mode, kind, pct) -> str:
    p = PAL[mode]
    s, size, mx, my = _layout(w, h)
    L, th, dx = size * 1.4, max(3.0, s * 0.006), size * 6 / 64
    gap = s * 0.016
    cx = w / 2
    y1 = my + size + s * 0.055
    y2 = y1 + th + gap
    x1 = cx - (L + dx) / 2
    x2 = x1 + dx
    o = [_mark(mx, my, size, mode)]
    for i, (x, y) in enumerate(((x1, y1), (x2, y2))):
        o.append(f'<clipPath id="c{i}"><rect x="{x:.2f}" y="{y:.2f}" width="{L:.2f}" height="{th:.2f}" rx="{th / 2:.2f}"/></clipPath>')
        o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{L:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{p["track"]}"/>')
    cols = (p["ink"], p["acc"])
    if kind == "still":
        f = float(pct) / 100
        for i, (x, y) in enumerate(((x1, y1), (x2, y2))):
            o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{L * f:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{cols[i]}"/>')
        return "".join(o), None
    D, seg = 5.0, L * 0.26
    for i, ((x, y), (t0, t1)) in enumerate(zip(((x1, y1), (x2, y2)), ((0.0, 3.6), (0.5, 4.1)))):
        a, b = x - seg, x + L
        o.append(f'<g clip-path="url(#c{i})"><rect x="{a:.2f}" y="{y:.2f}" width="{seg:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{cols[i]}">'
                 f'<animate attributeName="x" dur="{D}s" repeatCount="indefinite" calcMode="spline" '
                 f'values="{a:.2f};{a:.2f};{b:.2f};{b:.2f}" keyTimes="0;{t0 / D:.3f};{t1 / D:.3f};1" '
                 f'keySplines="0 0 1 1;0.45 0 0.55 1;0 0 1 1"/></rect></g>')
    return "".join(o), D


def opt2(w, h, mode, kind, pct) -> str:
    p = PAL[mode]
    s, size, mx, my = _layout(w, h)
    sw = 7
    ghost = f'<path d="{LOWER}" fill="none" stroke="{p["track"]}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    base = f'fill="none" stroke="{p["acc"]}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "still":
        f = float(pct) / 100
        live = f'<path d="{LOWER}" {base} stroke-dasharray="{LOWER_LEN * f:.2f} {LOWER_LEN * 2}"/>'
        D = None
    else:
        D, L = 6.0, LOWER_LEN
        live = (f'<path d="{LOWER}" {base} stroke-dasharray="{L} {L + 8}" stroke-dashoffset="{L + 4}">'
                f'<animate attributeName="stroke-dashoffset" dur="{D}s" repeatCount="indefinite" calcMode="spline" '
                f'values="{L + 4};0;0;{-(L + 4)};{-(L + 4)}" keyTimes="0;0.4;0.5;0.9;1" '
                f'keySplines="0.45 0 0.55 1;0 0 1 1;0.45 0 0.55 1;0 0 1 1"/></path>')
    g = f'<g transform="translate({mx:.2f} {my:.2f}) scale({size / 64:.4f})">{ghost}{live}</g>'
    return _mark(mx, my, size, mode, lower=False) + g, D


def opt3(w, h, mode, kind, pct) -> str:
    p = PAL[mode]
    s, size, mx, my = _layout(w, h)
    n = 10
    L = size * 1.5
    th = max(4.0, s * 0.012)
    gap = L * 0.03
    tw = (L - gap * (n - 1)) / n
    x0, y = w / 2 - L / 2, my + size + s * 0.05
    o = [_mark(mx, my, size, mode)]
    lit = round(float(pct) / 100 * n)
    D = 6.0
    for i in range(n):
        x = x0 + i * (tw + gap)
        col = _ramp(mode, i / (n - 1))
        o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{p["track"]}"/>')
        if kind == "still":
            if i < lit:
                o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{col}"/>')
        else:
            t_on = 0.3 + i * 0.35
            kt = [0, t_on, t_on + 0.3, 4.6, 5.4, D]
            o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="{th / 2:.2f}" fill="{col}" opacity="0">'
                     f'<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
                     f'keyTimes="{";".join(f"{k / D:.4f}" for k in kt)}"/></rect>')
    return "".join(o), (None if kind == "still" else D)


def svg(opt: str = "1", mode: str = "dark", kind: str = "still", pct: str = "60",
        width: str = "1920", height: str = "1080") -> str:
    w, h = int(width), int(height)
    body, dur = {"1": opt1, "2": opt2, "3": opt3}[str(opt)](w, h, mode, kind, pct)
    extra = f' data-dur="{dur:.1f}"' if dur else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{extra}>'
            f'<rect width="{w}" height="{h}" fill="{PAL[mode]["bg"]}"/>{body}</svg>')
