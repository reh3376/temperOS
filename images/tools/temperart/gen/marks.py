"""Step 2 mark candidates (ART-2.1), drawn on a 64-unit grid with no letters.

mark(candidate, mode) is one candidate in dark, light or mono colours.
sheet() is the review sheet: every candidate large, small, on light and dark, and in one colour.
Colours come from the chosen directions: A (dark) and C (light). They are candidates until Step 2 fixes the palette.
"""

from __future__ import annotations

import textwrap
from xml.sax.saxutils import escape

THIRD_PARTY = [{
    "what": "the renderer's default sans-serif font, used for the labels on the review sheet only",
    "licence": "not shipped",
}]

MODES = {
    "dark": dict(main="#dde2e7", accent="#e2c58c", tile="#20262c", ink="#e4e8ec", mute="#8c97a2"),
    "light": dict(main="#2d3842", accent="#a8895f", tile="#e3e7ea", ink="#1f2830", mute="#5d6c77"),
    "mono": dict(main="#000000", accent="#000000", tile="#ffffff", ink="#000000", mute="#555555"),
}

NAMES = {4: "Offset traces, simplified", 1: "Offset traces", 2: "Core and layers", 3: "Offset ring"}
IDEAS = {
    1: "Two stepped time traces, the second lagging the first: when it happened and when the system knew.",
    2: "A thick core under thinner layers, each shifted, like a read-only core with role layers.",
    3: "A ring split into two arcs, offset: a clock face without hands, and the two timestamps.",
}


def _shapes(n: int, main: str, accent: str) -> str:
    stroke = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if n == 1:
        path = "M8 22 H22 V12 H36 V28 H56"
        return ('<g transform="translate(3.3 4.9) scale(0.82)">'
                f'<path d="{path}" {stroke} stroke="{main}" stroke-width="6"/>'
                f'<path d="{path}" {stroke} stroke="{accent}" stroke-width="6" transform="translate(6 26)"/></g>')
    if n == 4:
        path = "M6 22 H26 V12 H50"
        return (f'<path d="{path}" {stroke} stroke="{main}" stroke-width="7"/>'
                f'<path d="{path}" {stroke} stroke="{accent}" stroke-width="7" transform="translate(6 26)"/>')
    if n == 2:
        return (f'<rect x="6" y="38" width="52" height="20" rx="4" fill="{main}"/>'
                f'<rect x="14" y="22" width="44" height="12" rx="3" fill="{main}"/>'
                f'<rect x="22" y="8" width="36" height="10" rx="3" fill="{accent}"/>')
    return ('<g transform="translate(5.1 5.1) scale(0.84)">'
            f'<path d="M10 32 A22 22 0 0 1 54 32" {stroke} stroke="{main}" stroke-width="8" transform="translate(-6 -2)"/>'
            f'<path d="M10 32 A22 22 0 0 0 54 32" {stroke} stroke="{accent}" stroke-width="8" transform="translate(6 2)"/></g>')


def mark(candidate: int, mode: str = "dark") -> str:
    candidate = int(candidate)
    c = MODES[mode]
    tile = "" if mode == "mono" else f'<rect width="64" height="64" rx="8" fill="{c["tile"]}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">{tile}'
            f'{_shapes(candidate, c["main"], c["accent"])}</svg>')


def _place(n: int, mode: str, x: float, y: float, size: float, tile: bool = True) -> str:
    c = MODES[mode]
    s = size / 64.0
    back = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size * 0.12:.1f}" fill="{c["tile"]}"/>' if tile else ""
    return f'{back}<g transform="translate({x} {y}) scale({s:.4f})">{_shapes(n, c["main"], c["accent"])}</g>'


def sheet() -> str:
    W, H = 3840, 2160
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="230" font-family="sans-serif" font-size="110" font-weight="600" fill="#1f2830">Step 2: mark candidates</text>',
         '<text x="160" y="305" font-family="sans-serif" font-size="44" fill="#5d6c77">Drawn on a 64-unit grid, no letters. Dark uses direction A, light uses direction C. Last row: one colour.</text>']
    for i in (1, 2, 3):
        x0 = 160 + (i - 1) * 1190
        p.append(f'<text x="{x0}" y="400" font-family="sans-serif" font-size="56" font-weight="600" fill="#1f2830">{i}  {escape(NAMES[i])}</text>')
        for k, line in enumerate(textwrap.wrap(IDEAS[i], 62)):
            p.append(f'<text x="{x0}" y="{452 + 38 * k}" font-family="sans-serif" font-size="30" fill="#5d6c77">{escape(line)}</text>')
        p.append(_place(i, "dark", x0, 530, 520))
        p.append(_place(i, "light", x0 + 560, 530, 520))
        for j, size in enumerate((16, 24, 32, 48, 64)):
            xs = x0 + j * 110
            p.append(_place(i, "dark", xs, 1100, size))
            p.append(_place(i, "light", xs, 1200, size))
        p.append(f'<text x="{x0}" y="1090" font-family="sans-serif" font-size="26" fill="#5d6c77">16, 24, 32, 48, 64 px: dark, then light</text>')
        p.append(_place(i, "mono", x0, 1360, 360, tile=False))
        p.append(_place(i, "mono", x0 + 420, 1360, 64, tile=False))
        p.append(_place(i, "mono", x0 + 520, 1360, 32, tile=False))
        p.append(_place(i, "mono", x0 + 580, 1360, 16, tile=False))
        p.append(f'<text x="{x0 + 420}" y="1480" font-family="sans-serif" font-size="26" fill="#5d6c77">one colour</text>')
    p.append("</svg>")
    return "\n".join(p)


def svg(kind: str = "sheet", candidate: str = "1", mode: str = "dark") -> str:
    return sheet() if kind == "sheet" else final_sheet() if kind == "final" else mark(int(candidate), mode)


def final_sheet() -> str:
    W, H = 3840, 2160
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="230" font-family="sans-serif" font-size="110" font-weight="600" fill="#1f2830">Mark, simplified: offset traces</text>',
         '<text x="160" y="305" font-family="sans-serif" font-size="44" fill="#5d6c77">One step per trace. Dark uses direction A, light uses direction C. Sizes 16, 24, 32, 48, 64, 128 px and one colour.</text>',
         _place(4, "dark", 160, 380, 900), _place(4, "light", 1120, 380, 900)]
    for j, size in enumerate((16, 24, 32, 48, 64, 128)):
        xs = 2200 + (j % 3) * 400
        ys = 400 + (j // 3) * 330
        p.append(_place(4, "dark", xs, ys, size))
        p.append(_place(4, "light", xs + 180, ys, size))
        p.append(f'<text x="{xs}" y="{ys + size + 40}" font-family="sans-serif" font-size="26" fill="#5d6c77">{size} px</text>')
    p.append(_place(4, "mono", 2200, 1100, 360, tile=False))
    p.append(_place(4, "mono", 2700, 1100, 64, tile=False))
    p.append(_place(4, "mono", 2820, 1100, 24, tile=False))
    p.append(_place(4, "mono", 2880, 1100, 16, tile=False))
    p.append('<text x="2700" y="1230" font-family="sans-serif" font-size="26" fill="#5d6c77">one colour, 64, 24, 16 px</text>')
    p.append("</svg>")
    return "\n".join(p)
