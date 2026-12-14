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
    "Hierarchy": ["isa-enterprise", "isa-site", "isa-area", "isa-line", "isa-cell", "isa-device", "isa-enterprise-top", "isa-site-top", "isa-area-top", "isa-line-top"],
    "Update": ["upd-slot-a", "upd-slot-b", "upd-pending", "upd-rolled-back"],
    "Governance": ["gov-conformant", "gov-refused", "gov-break-glass"],
    "Link": ["link-connected", "link-buffering", "link-cut-off"],
    "Identity": ["id-enrolled", "id-not-enrolled"],
}
LABELS = {
    "time-locked": "Time locked", "time-holdover": "Holdover", "time-lost": "Time lost",
    "isa-enterprise": "Enterprise", "isa-site": "Site", "isa-area": "Area", "isa-line": "Line or process", "isa-cell": "Cell or equipment group", "isa-device": "Instrument or device",
    "isa-enterprise-top": "Enterprise, top level", "isa-site-top": "Site, top level", "isa-area-top": "Area, top level", "isa-line-top": "Line, top level",
    "upd-slot-a": "Slot A active", "upd-slot-b": "Slot B active", "upd-pending": "Update pending", "upd-rolled-back": "Rolled back",
    "gov-conformant": "Conformant", "gov-refused": "Refused", "gov-break-glass": "Break-glass active",
    "link-connected": "Connected", "link-buffering": "Buffering", "link-cut-off": "Cut off",
    "id-enrolled": "Enrolled", "id-not-enrolled": "Not enrolled",
}

BODY = {
    "time-locked": f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 8.2 V14.4 Q12 16 13.6 16 H14.4 M9.4 10.4 H14.6" {S}/>',
    "time-holdover": f'<circle cx="12" cy="12" r="9" {S} stroke-dasharray="3.2 3"/><path d="M12 8.2 V14.4 Q12 16 13.6 16 H14.4 M9.4 10.4 H14.6" {S}/>',
    "time-lost": f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 8.2 V14.4 Q12 16 13.6 16 H14.4 M9.4 10.4 H14.6" {S}/><path d="M5.5 18.5 L18.5 5.5" {S}/>',
    "upd-slot-a": f'<rect x="3" y="5" width="8" height="14" rx="1.5" {F}/><rect x="13" y="5" width="8" height="14" rx="1.5" {S}/>',
    "upd-slot-b": f'<rect x="3" y="5" width="8" height="14" rx="1.5" {S}/><rect x="13" y="5" width="8" height="14" rx="1.5" {F}/>',
    "upd-pending": f'<rect x="3" y="3" width="8" height="10" rx="1.5" {S}/><rect x="13" y="3" width="8" height="10" rx="1.5" {S}/><path d="M12 15 V19" {S} stroke-dasharray="0.01 3.2"/><path d="M9.5 18.5 L12 21 L14.5 18.5" {S}/>',
    "upd-rolled-back": f'<rect x="3" y="3" width="8" height="10" rx="1.5" {S}/><rect x="13" y="3" width="8" height="10" rx="1.5" {S}/><path d="M4 18 H13" {S} stroke-dasharray="0.01 3.2"/><path d="M12 15.5 L15 18 L12 20.5" {S}/>',
    "gov-conformant": f'<path d="{SHIELD}" {S}/><path d="M8.5 12 L11 14.5 L15.5 9.5" {S}/>',
    "gov-refused": f'<path d="{SHIELD}" {S}/><path d="M9 9 L15 15 M15 9 L9 15" {S}/>',
    "gov-break-glass": f'<path d="{SHIELD}" {S}/><path d="M12.6 3.2 L10.4 8.6 L13.9 11.6 L10.7 15.6 L12 21.3" {S}/>',
    "link-connected": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M7.5 12 H16.5" {S}/>',
    "link-buffering": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M8.5 12 H9 M12 12 H12.5 M15.5 12 H16" {S}/>',
    "link-cut-off": f'<circle cx="5" cy="12" r="2.5" {F}/><circle cx="19" cy="12" r="2.5" {F}/><path d="M7.5 12 H9.5 M14.5 12 H16.5 M10 17 L14 7" {S}/>',
    "id-enrolled": f'<rect x="3" y="6" width="18" height="12" rx="2" {S}/><circle cx="8.5" cy="12" r="2" {F}/><path d="M13 10.5 H18 M13 13.5 H17" {S}/>',
    "id-not-enrolled": f'<rect x="3" y="6" width="18" height="12" rx="2" {S} stroke-dasharray="3 2.2"/><circle cx="8.5" cy="12" r="2" {S}/>',
}

_ISA = {
    "isa-cell": f'<rect x="3" y="3" width="18" height="18" rx="2.5" {S}/><rect x="6.5" y="6.5" width="4.2" height="4.2" rx="0.8" {F}/><rect x="13.3" y="6.5" width="4.2" height="4.2" rx="0.8" {S}/><rect x="6.5" y="13.3" width="4.2" height="4.2" rx="0.8" {S}/><rect x="13.3" y="13.3" width="4.2" height="4.2" rx="0.8" {F}/>',
    "isa-device": f'<circle cx="12" cy="9.5" r="6.5" {S}/><path d="M12 9.5 L15 6.5" {S}/><path d="M12 16 V21 M8.5 21 H15.5" {S}/>',
}
_STAR = ("M18.70 2.60 L19.35 4.31 L21.17 4.40 L19.75 5.54 L20.23 7.30 L18.70 6.30 L17.17 7.30 L17.65 5.54 L16.23 4.40 L18.05 4.31 Z")
_LV = f'stroke="{INK}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"'


def _hier(level: str, top: bool) -> str:
    """One icon for the four ISA-95 levels: triangle (enterprise), two circles (sites), three squares (areas), one bar (line).
    The shape that is filled names the level; a filled star in the corner marks the top level."""
    def fill(on):
        return f'fill="{INK}"' if on else 'fill="none"'
    o = ['<path d="M10.3 7.4 L7.9 10 M13.7 7.4 L16.1 10 M6 13.3 L4.2 15 M7.2 13.3 L11.2 15 M18 13.3 L19.8 15 M16.8 13.3 L12.8 15 M4.2 18.4 V20.6 M12 18.4 V20.6 M19.8 18.4 V20.6" fill="none" ' + _LV + '/>']
    o.append(f'<path d="M12 2.4 L15 7.4 H9 Z" {_LV} {fill(level == "enterprise")}/>')
    for cx in (6.4, 17.6):
        o.append(f'<circle cx="{cx}" cy="11.6" r="1.8" {_LV} {fill(level == "site")}/>')
    for cx in (4.2, 12, 19.8):
        o.append(f'<rect x="{cx - 1.8}" y="15" width="3.6" height="3.4" rx="0.5" {_LV} {fill(level == "area")}/>')
    o.append(f'<rect x="2.8" y="20.6" width="18.4" height="2" rx="0.6" {_LV} {fill(level == "line")}/>')
    if top:
        o.append(f'<path d="{_STAR}" fill="{INK}" stroke="{INK}" stroke-width="0.3" stroke-linejoin="round"/>')
    return "".join(o)


for _lv in ("enterprise", "site", "area", "line"):
    BODY["isa-" + _lv] = _hier(_lv, False)
    BODY["isa-" + _lv + "-top"] = _hier(_lv, True)
BODY["isa-cell"] = _ISA["isa-cell"]
BODY["isa-device"] = _ISA["isa-device"]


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
