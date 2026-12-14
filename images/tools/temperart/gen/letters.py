"""The temperOS lettering: a drawn monoline set, round caps, built to sit beside the mark's stepped traces.

Only the letters of the name and the abbreviation exist: t e m p r O S. Another name needs its letters drawn here first.
Each glyph is a stroked centre-line path with an outer left and right edge in units where the stroke is SW wide.
text(string, size) returns the strokes as SVG elements positioned from x = 0 with the baseline at y = 0 (y up is negative).
"""

from __future__ import annotations

THIRD_PARTY: list = []
SW = 11.0           # stroke width
XH = 60.0           # x-height, outer edge to outer edge
CAP = 74.0          # cap height
H = SW / 2
CT, CB = -(XH - H), -H          # centre-line top and bottom of lowercase bowls
D = CB - CT                     # bowl diameter (centre-line)

# name: (path data in the glyph's own box with its outer left edge at x = 0, outer width)
def _e():
    r = D / 2
    cx, cy = H + r, CT + r
    import math
    ex, ey = cx + r * math.cos(math.radians(38)), cy + r * math.sin(math.radians(38))
    return f"M{H} {cy:.2f} H{H + D:.2f} A{r} {r} 0 1 0 {ex:.2f} {ey:.2f}", D + SW


def _t():
    sx = 20.0
    return (f"M{sx} {-(XH + 14) + H:.1f} V-26 Q{sx} {CB} {sx + 17} {CB} H{sx + 22} M{H} {CT} H{sx + 24}", sx + 22 + H + 1.0)


def _m():
    a, b = H, H + 40
    return (f"M{a} {CT} V{CB} M{a} -30 C{a} {CT + 0.5} {a + 9} {CT} {a + 20} {CT} C{a + 33} {CT} {b} {CT + 6} {b} -28 V{CB} "
            f"M{b} -30 C{b} {CT + 0.5} {b + 9} {CT} {b + 20} {CT} C{b + 33} {CT} {b + 40} {CT + 6} {b + 40} -28 V{CB}", b + 40 + H)


def _p():
    r = D / 2
    cy = CT + r
    return (f"M{H} {CT} V{CB + 34:.1f} M{H} {cy:.2f} A{r} {r} 0 0 1 {H + D:.2f} {cy:.2f} A{r} {r} 0 0 1 {H} {cy:.2f}", D + SW)


def _r():
    a = H
    return f"M{a} {CT} V{CB} M{a} -30 C{a} {CT + 0.5} {a + 8} {CT} {a + 21} {CT}", a + 21 + H


def _O():
    rx, ry = 31.0, (CAP - SW) / 2
    cy = -(CAP / 2)
    return (f"M{H} {cy} A{rx} {ry} 0 0 1 {H + 2 * rx} {cy} A{rx} {ry} 0 0 1 {H} {cy}", 2 * rx + SW)


def _S():
    t, b = -(CAP - H), -H
    mid = (t + b) / 2
    L = (b - t) / 2
    w = 44.0
    x0, x1, xm = H, H + w, H + w / 2
    d = (f"M{x1 - 2:.1f} {t + 12:.1f} C{x1 - 7:.1f} {t + 3:.1f} {xm + 8:.1f} {t:.1f} {xm:.1f} {t:.1f} "
         f"C{x0 + 9:.1f} {t:.1f} {x0:.1f} {t + 6:.1f} {x0:.1f} {t + 0.36 * L:.1f} "
         f"C{x0:.1f} {mid - 0.30 * L:.1f} {xm - 10:.1f} {mid - 0.14 * L:.1f} {xm:.1f} {mid:.1f} "
         f"C{xm + 10:.1f} {mid + 0.14 * L:.1f} {x1:.1f} {mid + 0.30 * L:.1f} {x1:.1f} {b - 0.36 * L:.1f} "
         f"C{x1:.1f} {b - 6:.1f} {x1 - 9:.1f} {b:.1f} {xm:.1f} {b:.1f} "
         f"C{xm - 8:.1f} {b:.1f} {x0 + 6:.1f} {b - 3:.1f} {x0 + 1:.1f} {b - 12:.1f}")
    return d, w + SW


def _i():
    return f"M{H} {CT} V{CB} M{H} {-(XH + 15):.1f} h0.01", SW


def _d():
    r = D / 2
    cy = CT + r
    x = H + D
    return (f"M{x:.2f} {-(XH + 14) + H:.1f} V{CB} M{x:.2f} {cy:.2f} A{r} {r} 0 0 0 {H} {cy:.2f} A{r} {r} 0 0 0 {x:.2f} {cy:.2f}", D + SW)


GLYPHS = {"i": _i(), "d": _d(), "t": _t(), "e": _e(), "m": _m(), "p": _p(), "r": _r(), "O": _O(), "S": _S()}
# optical gap (outer edge to outer edge) between neighbours; round to round is tighter than stem to round
GAP = {"default": 12.0}
PAIR = {("t", "e"): -6.3, ("e", "m"): -6.3, ("m", "p"): -6.3, ("p", "e"): -6.3, ("e", "r"): -6.3, ("r", "O"): -6.0, ("O", "S"): 8.0}


def text(s: str, size: float, fill: str, sw: float | None = None, pair: dict | None = None) -> tuple[str, float, float]:
    """Return (svg group, width, cap height) at `size` = the cap height in px. `sw` is an optional stroke width in px."""
    k = size / CAP
    x = 0.0
    parts = []
    for i, ch in enumerate(s):
        d, w = GLYPHS[ch]
        parts.append(f'<path transform="translate({x:.2f} 0)" d="{d}"/>')
        x += w
        if i + 1 < len(s):
            x += (pair or PAIR).get((ch, s[i + 1]), GAP["default"])
    g = (f'<g transform="scale({k:.5f})" fill="none" stroke="{fill}" stroke-width="{SW if sw is None else sw / k:.3f}" stroke-linecap="round" stroke-linejoin="round">'
         + "".join(parts) + "</g>")
    return g, x * k, CAP * k


def svg(s: str = "temperOS", fill: str = "#222") -> str:
    g, w, cap = text(s, 168, fill)
    pad = 40
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 2 * pad:.1f} {cap + 2 * pad + 60:.1f}">'
            f'<rect width="100%" height="100%" fill="#f4f5f6"/><g transform="translate({pad} {pad + cap + 14})">{g}</g></svg>')
