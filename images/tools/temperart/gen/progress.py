"""Progress bars (ART-9.2): one standard bar and three temperOS-themed bars, animated SVG.

svg(kind, mode): kind is standard | traces | tempering | strata. standard and tempering: a top bar for the whole job and a faster bottom bar for each file. traces: as first shown.
strata: six bars, bottom up, bar n filling in 2**n seconds. Not text, not status colours.
"""

from __future__ import annotations

THIRD_PARTY: list = []
W, H = 1200, 320
PAL = {"dark": dict(bg="#20262c", track="#39424b", ink="#dde2e7", blue="#4f7fb5", accent="#e2c58c", mute="#8c97a2"),
       "light": dict(bg="#e3e7ea", track="#b9c4cb", ink="#2d3842", blue="#3b6ea5", accent="#a8895f", mute="#5d6c77")}
X0, X1 = 100, 1100
CYCLE = 6


def _anim(attr: str, values: str, times: str = "0;0.85;1", dur: int = CYCLE) -> str:
    return f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" values="{values}" keyTimes="{times}"/>'


def _tr(attr: str, pts, D: float, fmt=lambda v: f"{v:.1f}") -> str:
    """One animate element from (time, value) points over a D-second loop."""
    pts = sorted(pts, key=lambda q: q[0])
    if pts[0][0] > 0:
        pts.insert(0, (0.0, pts[0][1]))
    if pts[-1][0] < D:
        pts.append((D, pts[-1][1]))
    kts, prev = [], -1.0
    for a, _ in pts:
        a = max(a, prev + 1e-4)
        kts.append(min(a / D, 1.0))
        prev = a
    kts[0], kts[-1] = 0.0, 1.0
    return (f'<animate attributeName="{attr}" dur="{D}s" repeatCount="indefinite" values="{";".join(fmt(v) for _, v in pts)}" '
            f'keyTimes="{";".join(f"{k:.5f}" for k in kts)}"/>')


FILES, FILE_S = 4, 2.85
TOTAL = FILES * FILE_S          # the top bar fills in TOTAL seconds
LOOP = TOTAL + 1.0


def _two_bars(p, fill_top, fill_bot, h_top, h_bot, rx_top, rx_bot, y1=110, y2=230) -> str:
    """Top bar: all files, 0 to 100 %, slow. Bottom bar: the current file, 0 to 100 %, once per file, so it runs several times faster."""
    top = [(0, 0)]
    top += [(TOTAL, X1 - X0)]
    bot = [(0, 0)]
    for k in range(FILES):
        t0 = k * FILE_S
        bot += [(t0, 0), (t0 + FILE_S - 0.15, X1 - X0), (t0 + FILE_S - 0.001, X1 - X0)]
    bot += [(TOTAL, 0), (TOTAL + 0.001, X1 - X0)]
    return (f'<rect x="{X0}" y="{y1 - h_top / 2}" width="{X1 - X0}" height="{h_top}" rx="{rx_top}" fill="{p["track"]}"/>'
            f'<rect x="{X0}" y="{y1 - h_top / 2}" width="0" height="{h_top}" rx="{rx_top}" fill="{fill_top}">{_tr("width", top, LOOP)}</rect>'
            f'<rect x="{X0}" y="{y2 - h_bot / 2}" width="{X1 - X0}" height="{h_bot}" rx="{rx_bot}" fill="{p["track"]}"/>'
            f'<rect x="{X0}" y="{y2 - h_bot / 2}" width="0" height="{h_bot}" rx="{rx_bot}" fill="{fill_bot}">{_tr("width", bot, LOOP)}</rect>')


def standard(p) -> str:
    return _two_bars(p, p["blue"], p["blue"], 24, 24, 12, 12)


def _trace(y: float, x0: float, x1: float, dy: float = 34) -> str:
    a, b, c = x0 + (x1 - x0) * 0.22, x0 + (x1 - x0) * 0.52, x0 + (x1 - x0) * 0.78
    return f"M{x0} {y + dy} H{a} V{y} H{b} V{y + dy} H{c} V{y} H{x1}"


def traces(p) -> str:
    out = []
    for y, shift in ((70, 0), (190, 0)):
        d1, d2 = _trace(y, X0, X1), _trace(y + 56, X0 + 30, X1)
        L = 1900
        out.append(f'<path d="{d1}" fill="none" stroke="{p["track"]}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<path d="{d2}" fill="none" stroke="{p["track"]}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
        if y == 70:
            for d, col, lag in ((d1, p["ink"], 0), (d2, p["blue"], 0.12)):
                out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L} {L}" stroke-dashoffset="{L}">'
                           f'{_anim("stroke-dashoffset", f"{L};{L};0;0", f"0;{lag};{0.85};1")}</path>')
        else:
            for d, col, off in ((d1, p["ink"], 0), (d2, p["blue"], 40)):
                out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="320 {L}" stroke-dashoffset="320">'
                           f'<animate attributeName="stroke-dashoffset" dur="3.2s" repeatCount="indefinite" values="320;-{L - 320}"/></path>')
    return "".join(out)


def tempering(p) -> str:
    grad = (f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="{X0}" x2="{X1}"><stop offset="0" stop-color="#e8d19e"/><stop offset=".35" stop-color="#c0894d"/>'
            '<stop offset=".7" stop-color="#7b5d8e"/><stop offset="1" stop-color="#4f7fb5"/></linearGradient>')
    return f"<defs>{grad}</defs>" + _two_bars(p, "url(#g)", "url(#g)", 10, 10, 5, 5)


STRATA_D = 64


def strata(p) -> str:
    """Six bars, bottom up. Bar n fills 0 to 100 % in 2**n seconds and restarts; when the top bar (64 s) completes, everything restarts."""
    out = []
    ys = (260, 220, 180, 140, 100, 60)                # b1 is the bottom bar
    ops = (1.0, 0.8, 0.62, 0.46, 0.32, 0.2)
    for n, (y, op) in enumerate(zip(ys, ops), start=1):
        h = 22 if n == 1 else 16
        per = 2 ** n
        pts = []
        for j in range(STRATA_D // per):
            pts += [(j * per, 0), ((j + 1) * per - 0.01, X1 - X0)]
        col = p["ink"] if n == 1 else p["blue"]
        out.append(f'<rect x="{X0}" y="{y - h / 2}" width="{X1 - X0}" height="{h}" rx="3" fill="{p["track"]}" fill-opacity="0.5"/>'
                   f'<rect x="{X0}" y="{y - h / 2}" width="0" height="{h}" rx="3" fill="{col}" fill-opacity="{op}">{_tr("width", pts, STRATA_D)}</rect>')
    return "".join(out)


def svg(kind: str = "standard", mode: str = "dark") -> str:
    p = PAL[mode]
    body = {"standard": standard, "traces": traces, "tempering": tempering, "strata": strata}[kind](p)
    dur = {"standard": LOOP, "tempering": LOOP, "strata": STRATA_D, "traces": CYCLE}[kind]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" data-dur="{dur:.1f}"><rect width="{W}" height="{H}" rx="28" fill="{p["bg"]}"/>{body}</svg>'
