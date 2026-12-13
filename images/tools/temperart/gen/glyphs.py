"""Step 5 platform-state glyphs (ART-5.3): 18 single-colour glyphs on a 24-unit grid, in six groups.

Each state differs by shape (count, dash, break, direction), never by colour.
svg(name) is one glyph; svg("sheet") is the review sheet.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

THIRD_PARTY: list = []
INK = "#1f2830"
S = f'fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
F = f'fill="{INK}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"'
SHIELD = "M12 3 L20 6 V12 C20 17 16.5 20 12 21.5 C7.5 20 4 17 4 12 V6 Z"


def _sq(n: int, total: int = 3, y: float = 9.5) -> str:
    out = []
    for i in range(total):
        x = 2.5 + 7 * i
        if i < n:
            out.append(f'<rect x="{x}" y="{y}" width="5" height="5" rx="1" fill="{INK}"/>')
        else:
            out.append(f'<rect x="{x + 0.6}" y="{y + 0.6}" width="3.8" height="3.8" rx="0.6" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    return "".join(out)


GROUPS = {
    "Time": ["time-locked", "time-holdover", "time-lost"],
    "Durability": ["dur-node", "dur-line", "dur-plant"],
    "Update": ["upd-slot-a", "upd-slot-b", "upd-pending", "upd-rolled-back"],
    "Governance": ["gov-conformant", "gov-refused", "gov-break-glass"],
    "Link": ["link-connected", "link-buffering", "link-cut-off"],
    "Identity": ["id-enrolled", "id-not-enrolled"],
}
LABELS = {
    "time-locked": "Time locked", "time-holdover": "Holdover", "time-lost": "Time lost",
    "dur-node": "Held on the node", "dur-line": "Confirmed by the line", "dur-plant": "Confirmed by the plant",
    "upd-slot-a": "Slot A active", "upd-slot-b": "Slot B active", "upd-pending": "Update pending", "upd-rolled-back": "Rolled back",
    "gov-conformant": "Conformant", "gov-refused": "Refused", "gov-break-glass": "Break-glass active",
    "link-connected": "Connected", "link-buffering": "Buffering", "link-cut-off": "Cut off",
    "id-enrolled": "Enrolled", "id-not-enrolled": "Not enrolled",
}

BODY = {
    "time-locked": f'<circle cx="12" cy="12" r="9" {S}/><circle cx="12" cy="12" r="3" {F}/>',
    "time-holdover": f'<circle cx="12" cy="12" r="9" {S} stroke-dasharray="3.2 3"/><circle cx="12" cy="12" r="2.5" {S}/>',
    "time-lost": f'<circle cx="12" cy="12" r="9" {S}/><path d="M5.5 18.5 L18.5 5.5" {S}/>',
    "dur-node": _sq(1), "dur-line": _sq(2), "dur-plant": _sq(3) + f'<path d="M2.5 19 H21.5" {S}/>',
    "upd-slot-a": f'<rect x="3" y="5" width="8" height="14" rx="1.5" {F}/><rect x="13" y="5" width="8" height="14" rx="1.5" {S}/>',
    "upd-slot-b": f'<rect x="3" y="5" width="8" height="14" rx="1.5" {S}/><rect x="13" y="5" width="8" height="14" rx="1.5" {F}/>',
    "upd-pending": f'<rect x="3" y="3" width="8" height="10" rx="1.5" {S}/><rect x="13" y="3" width="8" height="10" rx="1.5" {S}/><path d="M12 15.5 V21 M9.5 18.5 L12 21 L14.5 18.5" {S}/>',
    "upd-rolled-back": f'<rect x="3" y="3" width="8" height="10" rx="1.5" {S}/><rect x="13" y="3" width="8" height="10" rx="1.5" {S}/><path d="M20 18 H9 M12 15.5 L9 18 L12 20.5" {S}/>',
    "gov-conformant": f'<path d="{SHIELD}" {S}/><path d="M8.5 12 L11 14.5 L15.5 9.5" {S}/>',
    "gov-refused": f'<path d="{SHIELD}" {S}/><path d="M9 9 L15 15 M15 9 L9 15" {S}/>',
    "gov-break-glass": f'<path d="{SHIELD}" {S}/><path d="M13 7 L9 13 H14 L11 18" {S}/>',
    "link-connected": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M7.5 12 H16.5" {S}/>',
    "link-buffering": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M8.5 12 H9 M12 12 H12.5 M15.5 12 H16" {S}/>',
    "link-cut-off": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M7.5 12 H9.5 M14.5 12 H16.5 M10 17 L14 7" {S}/>',
    "id-enrolled": f'<rect x="3" y="6" width="18" height="12" rx="2" {S}/><circle cx="8.5" cy="12" r="2" {F}/><path d="M13 10.5 H18 M13 13.5 H17" {S}/>',
    "id-not-enrolled": f'<rect x="3" y="6" width="18" height="12" rx="2" {S} stroke-dasharray="3 2.2"/><circle cx="8.5" cy="12" r="2" {S}/>',
}


def glyph(name: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">{BODY[name]}</svg>'


def sheet() -> str:
    W, H = 3840, 2160
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="220" font-family="sans-serif" font-size="100" font-weight="600" fill="#1f2830">Platform-state glyphs</text>',
         '<text x="160" y="290" font-family="sans-serif" font-size="42" fill="#5d6c77">18 states in six groups. One colour. Each state differs by shape: count, dash, break or direction. Small sizes: 32, 24, 16 px.</text>']
    for gi, (group, names) in enumerate(GROUPS.items()):
        x0 = 160 + gi * 600
        p.append(f'<text x="{x0}" y="400" font-family="sans-serif" font-size="30" letter-spacing="5" fill="#5d6c77">{escape(group.upper())}</text>')
        for i, n in enumerate(names):
            y = 450 + i * 400
            p.append(f'<g transform="translate({x0} {y}) scale(10)">{BODY[n]}</g>')
            p.append(f'<text x="{x0}" y="{y + 290}" font-family="sans-serif" font-size="30" fill="#1f2830">{escape(LABELS[n])}</text>')
            for j, s in enumerate((32, 24, 16)):
                p.append(f'<g transform="translate({x0 + 270 + j * 70} {y + 200 - s / 2}) scale({s / 24:.3f})">{BODY[n]}</g>')
    p.append("</svg>")
    return "\n".join(p)


def svg(name: str = "sheet") -> str:
    return sheet() if name == "sheet" else glyph(name)
