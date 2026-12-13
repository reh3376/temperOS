"""Slow-redraw screen savers (ART-9.1): simple line drawings of process equipment that redraw slowly, then flow, then fade.

svg(scene, mode, t, dur): scene is feed-hex, cip, reactor or filling. With no t the result is the animated SVG
(SMIL, one cycle of `dur` seconds: draw, fill, flow, hold, fade, repeat). With t between 0 and 1 it is one still
frame of that cycle, used for review images. Greys and one cool blue only: no red, amber or green.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

THIRD_PARTY: list = []
W, H = 1920, 1080
PAL = {"dark": dict(bg0="#1c2227", bg1="#0f1215", ink="#9aa6b1", blue="#4f7fb5", flow="#8fb3dd"),
       "light": dict(bg0="#c3ccd2", bg1="#a9b3ba", ink="#33404a", blue="#3b6ea5", flow="#3b6ea5")}
STYLE = {"vessel": (4.0, 0.95), "pipe": (3.5, 0.85), "detail": (2.5, 0.65)}
DRAW0, DRAW1, FILL1, FADE0, FADE1 = 0.03, 0.66, 0.76, 0.93, 0.99


@dataclass
class El:
    d: str
    layer: str = "pipe"
    weight: float = 1.0
    flow: bool = False
    clip: Optional[str] = None
    rect: Optional[tuple] = None
    level: float = 0.6
    # used by scenes2 only (timed scenes); all optional
    track: Optional[list] = None      # fluid level over process time: [(t, level)]
    fw: Optional[list] = None         # flow windows in process time: [(t0, t1)]
    tx: Optional[list] = None         # translate x track
    ty: Optional[list] = None         # translate y track
    op: Optional[list] = None         # opacity track
    rot: Optional[tuple] = None       # (cx, cy, [(t, degrees)])
    dtrack: Optional[list] = None     # path data over time: [(t, d)]
    appear: bool = False              # not drawn on, only faded in by op


def _len(pts) -> float:
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def pipe(pts, r: float = 18, flow: bool = True, layer: str = "pipe") -> El:
    pts = [q for i, q in enumerate(pts) if i == 0 or q != pts[i - 1]]
    d = [f"M{pts[0][0]} {pts[0][1]}"]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.dist((x0, y0), (x1, y1)), math.dist((x1, y1), (x2, y2))
        k1, k2 = min(r, l1 / 2) / l1, min(r, l2 / 2) / l2
        d.append(f"L{x1 + (x0 - x1) * k1:.1f} {y1 + (y0 - y1) * k1:.1f} Q{x1} {y1} {x1 + (x2 - x1) * k2:.1f} {y1 + (y2 - y1) * k2:.1f}")
    d.append(f"L{pts[-1][0]} {pts[-1][1]}")
    return El(" ".join(d), layer, _len(pts) / 90, flow)


def vessel_d(x, y, w, h, top=60, bottom=60, cone=False) -> str:
    d = f"M{x} {y + top} Q{x} {y} {x + w / 2} {y} Q{x + w} {y} {x + w} {y + top} V{y + h - bottom}"
    if cone:
        d += f" L{x + w / 2} {y + h} L{x} {y + h - bottom} Z"
    else:
        d += f" Q{x + w} {y + h} {x + w / 2} {y + h} Q{x} {y + h} {x} {y + h - bottom} Z"
    return d


def vessel(x, y, w, h, level=0.55, top=60, bottom=60, cone=False, legs=True, fluid=True) -> list[El]:
    d = vessel_d(x, y, w, h, top, bottom, cone)
    out = [El(d, "vessel", (2 * (w + h)) / 260)]
    if legs:
        yb = y + h - (0 if cone else bottom * 0.35)
        out.append(El(f"M{x + w * 0.12} {yb} V{y + h + 70} M{x + w * 0.88} {yb} V{y + h + 70}", "detail", 0.6, False))
    if fluid:
        out.append(El("", "fluid", 0, False, clip=d, rect=(x, y, w, h), level=level))
    return out


def valve(x, y, vert=False) -> El:
    if vert:
        return El(f"M{x - 12} {y - 14} L{x + 12} {y + 14} H{x - 12} L{x + 12} {y - 14} Z", "detail", 0.2)
    return El(f"M{x - 14} {y - 12} L{x + 14} {y + 12} V{y - 12} L{x - 14} {y + 12} Z", "detail", 0.2)


def circle_d(cx, cy, r) -> str:
    return f"M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0"


def pump(cx, cy, dir=1, inline=False) -> list[El]:
    r = 46
    out = [El(circle_d(cx, cy, r), "vessel", 1.6)]
    out.append(El(f"M{cx - 26} {cy + 12} Q{cx} {cy - 38} {cx + 26} {cy + 12}", "detail", 0.4))
    if inline:
        out.append(El(f"M{cx - r} {cy} H{cx - r - 40} M{cx + r} {cy} H{cx + r + 40}", "pipe", 0.6, False))
    else:
        out.append(El(f"M{cx - dir * r} {cy} H{cx - dir * (r + 44)} M{cx} {cy - r} V{cy - r - 44}", "pipe", 0.8, False))
    mx = cx + dir * r if not inline else cx - 30
    if inline:
        out.append(El(f"M{cx - 30} {cy - r} V{cy - r - 40} H{cx + 30} V{cy - r}", "vessel", 0.9))
    else:
        x0, x1 = sorted((mx, mx + dir * 100))
        out.append(El(f"M{x0} {cy - 34} H{x1} V{cy + 34} H{x0}", "vessel", 1.0))
    out.append(El(f"M{cx - 70} {cy + r + 26} H{cx + 70} M{cx - 34} {cy + r} V{cy + r + 26} M{cx + 34} {cy + r} V{cy + r + 26}", "detail", 0.6))
    return out


def instrument(x, y, tx, ty) -> list[El]:
    return [El(f"M{x} {y} L{tx} {ty}", "detail", 0.3),
            El(circle_d(x, y, 20) + f" M{x - 20} {y} H{x + 20}", "detail", 0.4)]


def hex_st(x, y, w, h) -> list[El]:
    out = [El(f"M{x} {y + 10} Q{x} {y} {x + 10} {y} H{x + w - 10} Q{x + w} {y} {x + w} {y + 10} V{y + h - 10} Q{x + w} {y + h} {x + w - 10} {y + h} H{x + 10} Q{x} {y + h} {x} {y + h - 10} Z", "vessel", 2.4),
           El(f"M{x - 24} {y + 10} V{y + h - 10} H{x} M{x - 24} {y + 10} H{x} M{x + w} {y + 10} H{x + w + 24} V{y + h - 10} H{x + w}", "vessel", 1.2)]
    for k in (1, 2, 3):
        yy = y + h * k / 4
        out.append(El(f"M{x + 6} {yy} H{x + w - 6}", "detail", 0.9))
    out.append(El(f"M{x + w * 0.35} {y} V{y + h} M{x + w * 0.65} {y} V{y + h}", "detail", 0.4))
    out.append(El(f"M{x + w * 0.18} {y} V{y - 44} M{x + w * 0.82} {y + h} V{y + h + 44}", "pipe", 0.6, False))
    return out


def agitator(x, top, bottom, blades) -> list[El]:
    out = [El(f"M{x - 34} {top - 54} H{x + 34} V{top} H{x - 34} Z", "vessel", 0.8), El(f"M{x} {top} V{bottom}", "detail", 0.9)]
    for by in blades:
        out.append(El(f"M{x - 52} {by} H{x + 52}", "detail", 0.6))
    return out


def spray_ball(x, y) -> list[El]:
    d = circle_d(x, y, 16)
    for a in range(0, 360, 45):
        r = math.radians(a)
        d += f" M{x + 22 * math.cos(r):.1f} {y + 22 * math.sin(r):.1f} L{x + 44 * math.cos(r):.1f} {y + 44 * math.sin(r):.1f}"
    return [El(d, "detail", 1.0)]


def bottle(x, y, level=0.0) -> list[El]:
    body = f"M{x - 30} {y - 72} Q{x - 30} {y - 90} {x - 14} {y - 90} H{x + 14} Q{x + 30} {y - 90} {x + 30} {y - 72} V{y - 14} Q{x + 30} {y} {x + 16} {y} H{x - 16} Q{x - 30} {y} {x - 30} {y - 14} Z"
    out = [El(body, "vessel", 0.8), El(f"M{x - 12} {y - 90} V{y - 130} H{x + 12} V{y - 90}", "vessel", 0.5)]
    if level:
        out.append(El("", "fluid", 0, False, clip=body, rect=(x - 30, y - 90, 60, 90), level=level))
    return out


def scene_feed_hex() -> list[El]:
    e: list[El] = []
    e.append(El("M100 940 H1820", "detail", 1.4))
    e += vessel(180, 380, 240, 500, level=0.62, top=70, bottom=50)
    e += [pipe([(420, 800), (520, 800), (520, 800), (574, 800)]), valve(470, 800)]
    e += pump(620, 800)
    e += [pipe([(620, 710), (620, 640), (840, 640)]), valve(620, 680, True)]
    e += hex_st(860, 580, 400, 120)
    e += [pipe([(1284, 640), (1390, 640), (1390, 500), (1480, 500)]), valve(1340, 640)]
    e += vessel(1480, 250, 280, 640, level=0.7, top=80, bottom=130, cone=True, legs=False)
    e += agitator(1620, 250, 720, [650, 710])
    e += [El("M1520 790 V940 M1720 790 V940", "detail", 0.6)]
    e += [pipe([(932, 536), (932, 470), (800, 470)], flow=True), pipe([(1188, 744), (1188, 820), (1310, 820)], flow=True)]
    e += instrument(1390, 560, 1390, 640) + instrument(760, 590, 760, 640)
    return e


def scene_cip() -> list[El]:
    e: list[El] = [El("M100 960 H1820", "detail", 1.4)]
    for i, x in enumerate((140, 270, 400)):
        e += vessel(x, 120, 100, 190, level=(0.35, 0.5, 0.7)[i], top=30, bottom=30, legs=False)
        e += [El(f"M{x + 50} 310 V400", "pipe", 0.5, False), valve(x + 50, 350, True)]
    e += [pipe([(190, 400), (190, 430), (540, 430)]), pipe([(320, 400), (320, 430)], flow=False), pipe([(450, 400), (450, 430)], flow=False)]
    e += pump(610, 430, inline=True)
    e += [pipe([(696, 430), (780, 430), (780, 250), (1250, 250), (1250, 400)])]
    e += spray_ball(1250, 440)
    e += vessel(1090, 310, 320, 560, level=0.25, top=70, bottom=100, cone=True, legs=False)
    e += [El("M1120 790 V960 M1380 790 V960", "detail", 0.6)]
    e += [pipe([(1250, 810), (1250, 880), (1010, 880)]), valve(1250, 850, True)]
    e += pump(920, 880, inline=True)
    e += [pipe([(834, 880), (330, 880)])]
    e += vessel(140, 640, 190, 300, level=0.5, top=50, bottom=50, legs=False)
    e += instrument(1250, 520, 1250, 440) + instrument(780, 330, 780, 400)
    return e


def scene_reactor() -> list[El]:
    e: list[El] = [El("M100 960 H1820", "detail", 1.4)]
    e += vessel(760, 260, 400, 540, level=0.6, top=90, bottom=90, legs=False)
    e += [El("M720 400 V780 M1200 400 V780", "detail", 0.8), El("M720 400 H760 M1160 400 H1200 M720 780 H760 M1160 780 H1200", "detail", 0.4)]
    e += agitator(960, 260, 700, [560, 690])
    e += [El("M785 420 V700 M1135 420 V700", "detail", 0.6), El("M740 780 V960 M1180 780 V960", "detail", 0.6)]
    e += vessel(240, 120, 190, 300, level=0.55, top=40, bottom=60, cone=True, legs=False)
    e += [pipe([(335, 420), (335, 470), (430, 470)]), valve(380, 470)] + pump(480, 470, inline=True)
    e += [pipe([(526, 470), (640, 470), (640, 170), (960, 170), (960, 215)])]
    e += [pipe([(1060, 270), (1060, 200), (1445, 200), (1445, 320)])]
    e += hex_st(1415, 320, 60, 280)[:1] + [El("M1425 330 V590 M1445 330 V590 M1465 330 V590", "detail", 0.9)]
    e += [pipe([(1445, 600), (1445, 690)]), valve(1445, 650, True)]
    e += vessel(1330, 690, 230, 240, level=0.4, top=40, bottom=40, legs=False)
    e += [pipe([(1200, 440), (1290, 440)]), valve(1250, 440), pipe([(1200, 740), (1290, 740)]), valve(1250, 740)]
    e += [pipe([(960, 800), (960, 880), (526, 880)])] + pump(480, 880, inline=True) + [pipe([(434, 880), (370, 880)])]
    e += vessel(180, 700, 190, 240, level=0.45, top=40, bottom=40, legs=False)
    e += instrument(1060, 230, 1060, 200)
    return e


def scene_filling() -> list[El]:
    e: list[El] = [El("M100 880 H1820", "detail", 1.0)]
    e += [El("M100 800 H1820 V850 H100 Z", "vessel", 2.4)]
    for x in range(160, 1800, 160):
        e.append(El(circle_d(x, 825, 9), "detail", 0.18))
    e += [El("M300 850 V880 M960 850 V880 M1620 850 V880", "detail", 0.4)]
    e += vessel(140, 120, 240, 290, level=0.65, top=50, bottom=80, cone=True, legs=False)
    e += [pipe([(260, 410), (260, 470), (820, 470), (820, 510)])]
    e += [El("M590 510 H1050 V560 H590 Z", "vessel", 1.2)]
    for nx in (670, 820, 970):
        e.append(El(f"M{nx} 560 V620 L{nx - 10} 640 H{nx + 10} L{nx} 620", "detail", 0.5))
    e += [El("M1320 470 H1520 V650 H1320 Z", "vessel", 1.2), El("M1420 470 V420 M1390 420 H1450 M1420 650 V716", "detail", 0.8)]
    xs = list(range(220, 1780, 150))
    for i, x in enumerate(xs):
        lvl = 0.0 if x < 720 else (0.7 if x < 1000 else 0.8)
        e += bottle(x, 800, lvl)
        if x > 1300:
            e.append(El(f"M{x - 14} {800 - 130} H{x + 14}", "detail", 0.15))
    return e


SCENES = {"feed-hex": scene_feed_hex, "cip": scene_cip, "reactor": scene_reactor, "filling": scene_filling}
NAMES = {"feed-hex": "Feed tank, pump and heat exchanger into a fermenter", "cip": "Clean-in-place circuit",
         "reactor": "Jacketed reactor with condenser", "filling": "Bottle filling line"}


def plen(d: str) -> float:
    """Approximate length of a path made of M, L, H, V, Q, a and Z (what this module draws)."""
    import re
    toks = re.findall(r"[MLHVQaZ]|-?\d+\.?\d*", d)
    i, x, y, sx, sy, total = 0, 0.0, 0.0, 0.0, 0.0, 0.0
    cmd = ""
    def num(n):
        nonlocal i
        v = [float(t) for t in toks[i:i + n]]
        i += n
        return v
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd == "Z":
                total += math.dist((x, y), (sx, sy)); x, y = sx, sy
            continue
        if cmd == "M":
            x, y = num(2); sx, sy = x, y; cmd = "L"
        elif cmd == "L":
            nx, ny = num(2); total += math.dist((x, y), (nx, ny)); x, y = nx, ny
        elif cmd == "H":
            nx, = num(1); total += abs(nx - x); x = nx
        elif cmd == "V":
            ny, = num(1); total += abs(ny - y); y = ny
        elif cmd == "Q":
            cx, cy, nx, ny = num(4)
            total += (math.dist((x, y), (nx, ny)) + math.dist((x, y), (cx, cy)) + math.dist((cx, cy), (nx, ny))) / 2
            x, y = nx, ny
        elif cmd == "a":
            r, _, _, _, _, dx, dy = num(7)
            total += math.pi * r; x += dx; y += dy
        else:
            i += 1
    return total + 2


def _times(els: list[El]) -> list[tuple[float, float]]:
    drawn = [e for e in els if e.layer != "fluid"]
    total = sum(max(e.weight, 0.15) for e in drawn)
    out, cur = [], DRAW0
    span = DRAW1 - DRAW0
    for e in els:
        if e.layer == "fluid":
            out.append((DRAW1, FILL1))
            continue
        w = max(e.weight, 0.15) / total * span
        out.append((cur, cur + w))
        cur += w
    return out


def svg(scene: str = "feed-hex", mode: str = "dark", t: str = "", dur: str = "120") -> str:
    p = PAL[mode]
    els = SCENES[scene]()
    times = _times(els)
    D = float(dur)
    tt = float(t) if t != "" else None
    body: list[str] = []
    defs: list[str] = []
    flows: list[str] = []
    for i, (e, (s, f)) in enumerate(zip(els, times)):
        sw, op = STYLE.get(e.layer, (2.5, 0.6))
        if e.layer == "fluid":
            x, y, w, h = e.rect
            ytop, ybot = y + h * (1 - e.level), y + h
            defs.append(f'<clipPath id="c{i}"><path d="{e.clip}"/></clipPath>')
            if tt is None:
                body.append(f'<g clip-path="url(#c{i})"><rect x="{x}" y="{ytop:.1f}" width="{w}" height="{h * e.level:.1f}" fill="{p["blue"]}" fill-opacity="0.45">'
                            f'<animate attributeName="y" dur="{D}s" repeatCount="indefinite" values="{ybot};{ybot};{ytop:.1f};{ytop:.1f}" keyTimes="0;{s:.4f};{f:.4f};1"/>'
                            f'<animate attributeName="height" dur="{D}s" repeatCount="indefinite" values="0;0;{h * e.level:.1f};{h * e.level:.1f}" keyTimes="0;{s:.4f};{f:.4f};1"/></rect></g>')
            else:
                k = min(1, max(0, (tt - s) / (f - s)))
                if k > 0:
                    body.append(f'<g clip-path="url(#c{i})"><rect x="{x}" y="{ybot - h * e.level * k:.1f}" width="{w}" height="{h * e.level * k:.1f}" fill="{p["blue"]}" fill-opacity="0.45"/></g>')
            continue
        L = plen(e.d)
        attrs = f'd="{e.d}" fill="none" stroke="{p["ink"]}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linejoin="round" stroke-dasharray="{L:.1f} {L:.1f}"'
        if tt is None:
            body.append(f'<path {attrs} stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" dur="{D}s" repeatCount="indefinite" values="{L:.1f};{L:.1f};0;0" keyTimes="0;{s:.4f};{f:.4f};1"/></path>')
        else:
            k = min(1, max(0, (tt - s) / (f - s)))
            if k > 0:
                body.append(f'<path {attrs} stroke-dashoffset="{L * (1 - k):.1f}"/>')
        if e.flow and e.d:
            flows.append(f'<path d="{e.d}" fill="none" stroke="{p["flow"]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="6 30">'
                         f'<animate attributeName="stroke-dashoffset" from="0" to="-72" dur="9s" repeatCount="indefinite"/></path>')
    grad = (f'<radialGradient id="bg" cx="0.5" cy="0.5" r="0.8"><stop offset="0" stop-color="{p["bg0"]}"/><stop offset="1" stop-color="{p["bg1"]}"/></radialGradient>')
    flow_g = ""
    if flows and tt is None:
        flow_g = (f'<g opacity="0">{"".join(flows)}<animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" '
                  f'values="0;0;0.85;0.85;0;0" keyTimes="0;{FILL1:.2f};{FILL1 + 0.04:.2f};{FADE0};{FADE1};1"/></g>')
    fade_open = fade_close = ""
    if tt is None:
        fade_open = (f'<g><animate attributeName="opacity" dur="{D}s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;{FADE0};{FADE1};1"/>')
        fade_close = "</g>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{grad}{"".join(defs)}</defs>'
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{fade_open}{"".join(body)}{flow_g}{fade_close}</svg>')
