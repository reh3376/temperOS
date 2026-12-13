"""Step 1 style boards (ART-1.1): one SVG sheet per candidate direction.

Each board shows a palette, a background study, three sample icons, a pair of
state glyphs and a type sample. They show palette, texture and weight. They are
not finished art, and every colour here is a candidate that Step 2 may change.
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

W, H = 3840, 2160
THIRD_PARTY = [{
    "what": "the renderer's default sans-serif and monospace fonts, used as stand-ins in the type sample",
    "licence": "not shipped; not a brand choice. The brand typeface is chosen in Step 2 (ART-2.6).",
}]

DIRECTIONS = {
    "a": dict(
        title="Direction A", name="Tempered steel", mood="Industrial and quiet: cool grey steel, one tempering gradient as the accent",
        bg="#20262c", panel="#29313a", ink="#e4e8ec", mute="#8c97a2", line="#d3d9e0",
        palette=[("Steel 900", "#1b2026"), ("Steel 700", "#39424b"), ("Steel 400", "#8c97a2"),
                 ("Steel 100", "#dde2e7"), ("Temper straw", "#e2c58c"), ("Temper blue", "#4f7fb5")],
        main=dict(fill="none", stroke="#d3d9e0", sw=3), detail=dict(fill="#e2c58c", stroke="none", sw=0),
    ),
    "b": dict(
        title="Direction B", name="Two traces", mood="Technical and precise: a near-black field, two offset time traces, one cool accent",
        bg="#0d1015", panel="#161b22", ink="#e6ebf0", mute="#7d8896", line="#5aa0e6",
        palette=[("Black", "#0b0e12"), ("Ink", "#1a2029"), ("Grid", "#2a323d"),
                 ("Trace grey", "#8e9aa8"), ("Haze", "#cbd3dc"), ("Trace blue", "#5aa0e6")],
        main=dict(fill="none", stroke="#5aa0e6", sw=2.4), detail=dict(fill="#8e9aa8", stroke="none", sw=0),
    ),
    "c": dict(
        title="Direction C", name="Strata", mood="Structured and calm: a thick core under thinner layers, muted neutrals",
        bg="#e3e7ea", panel="#d3d9de", ink="#1f2830", mute="#5d6c77", line="#2d3842",
        palette=[("Core", "#2d3842"), ("Layer 1", "#4a5a66"), ("Layer 2", "#6c7e8a"),
                 ("Layer 3", "#93a3ad"), ("Layer 4", "#b9c4cb"), ("Bronze", "#a8895f")],
        main=dict(fill="#4a5a66", stroke="none", sw=0), detail=dict(fill="#b9c4cb", stroke="none", sw=0),
    ),
    "d": dict(
        title="Direction D", name="Slate", mood="Plain and legible: light grey, one cool blue, large quiet shapes, close to an ISA-101 screen",
        bg="#eef0f3", panel="#dfe3e8", ink="#2a3138", mute="#6a7681", line="#3b6ea5",
        palette=[("Slate 900", "#2a3138"), ("Slate 500", "#7b8792"), ("Slate 200", "#cfd6dd"),
                 ("Slate 100", "#e8ebee"), ("Blue 600", "#3b6ea5"), ("Blue 200", "#b7cde3")],
        main=dict(fill="#3b6ea5", stroke="none", sw=0), detail=dict(fill="#e8ebee", stroke="none", sw=0),
    ),
}


def _attrs(style: dict, extra: str = "") -> str:
    return (f'fill="{style["fill"]}" stroke="{style["stroke"]}" stroke-width="{style["sw"]}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}').strip()


def _icon(kind: str, d: dict, x: float, y: float, scale: float = 2.5) -> str:
    m, dt = d["main"], d["detail"]
    g = [f'<g transform="translate({x} {y}) scale({scale})">']
    if kind == "gateway":
        g += [f'<rect x="14" y="34" width="68" height="34" rx="6" {_attrs(m)}/>',
              f'<circle cx="30" cy="51" r="3.6" {_attrs(dt)}/>', f'<circle cx="46" cy="51" r="3.6" {_attrs(dt)}/>',
              f'<path d="M66 34 V16 M57 24 H75" fill="none" stroke="{m["stroke"] if m["stroke"] != "none" else m["fill"]}" '
              f'stroke-width="{max(m["sw"], 3)}" stroke-linecap="round"/>']
    elif kind == "server":
        for i, yy in enumerate((16, 38, 60)):
            g += [f'<rect x="16" y="{yy}" width="64" height="18" rx="5" {_attrs(m)}/>',
                  f'<circle cx="68" cy="{yy + 9}" r="3.2" {_attrs(dt)}/>']
    else:  # station
        g += [f'<rect x="12" y="14" width="72" height="48" rx="5" {_attrs(m)}/>',
              f'<rect x="40" y="62" width="16" height="12" {_attrs(m)}/>',
              f'<path d="M28 78 H68" fill="none" stroke="{m["stroke"] if m["stroke"] != "none" else m["fill"]}" '
              f'stroke-width="{max(m["sw"], 3)}" stroke-linecap="round"/>',
              f'<rect x="20" y="22" width="56" height="32" rx="2" {_attrs(dt)}/>']
    g.append("</g>")
    return "".join(g)


def _glyph(kind: str, d: dict, x: float, y: float, scale: float = 2.5) -> str:
    ink = d["line"]
    if kind == "locked":
        inner = (f'<circle cx="48" cy="48" r="30" fill="none" stroke="{ink}" stroke-width="6"/>'
                 f'<circle cx="48" cy="48" r="9" fill="{ink}"/>')
    else:
        inner = (f'<circle cx="48" cy="48" r="30" fill="none" stroke="{ink}" stroke-width="6" stroke-dasharray="11 8"/>'
                 f'<circle cx="48" cy="48" r="9" fill="none" stroke="{ink}" stroke-width="4"/>')
    return f'<g transform="translate({x} {y}) scale({scale})">{inner}</g>'


def _study(key: str, d: dict, x: int, y: int, w: int, h: int) -> str:
    out = [f'<g transform="translate({x} {y})"><clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath><g clip-path="url(#clip)">']
    if key == "a":
        out += ['<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1">'
                '<stop offset="0" stop-color="#3b444d"/><stop offset="1" stop-color="#1a1f24"/></linearGradient>',
                '<filter id="brush" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
                'baseFrequency="0.0007 0.85" numOctaves="2" seed="4"/><feColorMatrix type="matrix" '
                'values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.5 0 0 0 -0.12"/></filter>',
                '<linearGradient id="temper" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e8d19e"/>'
                '<stop offset="0.35" stop-color="#c0894d"/><stop offset="0.7" stop-color="#7b5d8e"/>'
                '<stop offset="1" stop-color="#4f7fb5"/></linearGradient>',
                f'<rect width="{w}" height="{h}" fill="url(#steel)"/>',
                f'<rect width="{w}" height="{h}" fill="#000" filter="url(#brush)"/>',
                f'<rect x="0" y="{int(h * 0.72)}" width="{w}" height="14" fill="url(#temper)"/>']
    elif key == "b":
        out.append(f'<rect width="{w}" height="{h}" fill="{d["bg"]}"/>')
        for gy in range(120, h, 120):
            out.append(f'<path d="M0 {gy} H{w}" stroke="#2a323d" stroke-width="1.5" opacity="0.55"/>')

        def trace(dx: float) -> str:
            pts = []
            for px in range(0, w + 12, 12):
                t = (px - dx) / 260.0
                v = h * 0.5 + 150 * math.sin(t) + 60 * math.sin(2.3 * t + 1.0)
                pts.append(f"{px},{v:.1f}")
            return "M" + " L".join(pts)

        out += [f'<path d="{trace(0)}" fill="none" stroke="#5aa0e6" stroke-width="4"/>',
                f'<path d="{trace(170)}" fill="none" stroke="#8e9aa8" stroke-width="4" opacity="0.85"/>']
        for px in (420, 980, 1520, 2060):
            t0 = (px) / 260.0
            v0 = h * 0.5 + 150 * math.sin(t0) + 60 * math.sin(2.3 * t0 + 1.0)
            out.append(f'<path d="M{px} {v0:.1f} H{px + 170}" stroke="#cbd3dc" stroke-width="2" stroke-dasharray="6 8" opacity="0.7"/>')
    elif key == "c":
        out.append(f'<rect width="{w}" height="{h}" fill="#e3e7ea"/>')
        bands = [(400, "#2d3842"), (260, "#4a5a66"), (190, "#6c7e8a"), (140, "#93a3ad"), (100, "#b9c4cb")]
        yy = h
        for height, colour in bands:
            yy -= height
            out.append(f'<rect x="0" y="{yy}" width="{w}" height="{height}" fill="{colour}"/>')
            out.append(f'<rect x="0" y="{yy}" width="{w}" height="3" fill="#1f2830" opacity="0.25"/>')
        out.append(f'<rect x="0" y="{h - 400 - 5}" width="{w}" height="5" fill="#a8895f"/>')
    else:
        out += [f'<rect width="{w}" height="{h}" fill="#eef0f3"/>',
                f'<rect x="{int(w * 0.06)}" y="{int(h * 0.12)}" width="{int(w * 0.5)}" height="{int(h * 0.62)}" rx="40" fill="#dfe3e8"/>',
                f'<rect x="{int(w * 0.44)}" y="{int(h * 0.3)}" width="{int(w * 0.5)}" height="{int(h * 0.58)}" rx="40" fill="#cfd6dd"/>',
                f'<rect x="{int(w * 0.62)}" y="{int(h * 0.08)}" width="{int(w * 0.3)}" height="{int(h * 0.16)}" rx="28" fill="#3b6ea5"/>']
    out.append(f'</g><rect width="{w}" height="{h}" rx="18" fill="none" stroke="{d["mute"]}" stroke-opacity="0.45" stroke-width="3"/></g>')
    return "".join(out)


def _label(text: str, x: int, y: int, d: dict, size: int = 28) -> str:
    return (f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" letter-spacing="5" '
            f'fill="{d["mute"]}">{escape(text.upper())}</text>')


def svg(direction: str) -> str:
    d = DIRECTIONS[direction]
    ink, mute = d["ink"], d["mute"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             f'<rect width="{W}" height="{H}" fill="{d["bg"]}"/>',
             f'<text x="160" y="250" font-family="sans-serif" font-size="120" font-weight="600" fill="{ink}">{escape(d["title"])}: {escape(d["name"])}</text>',
             f'<text x="160" y="330" font-family="sans-serif" font-size="46" fill="{mute}">{escape(d["mood"])}</text>']
    # palette
    parts.append(_label("Palette", 160, 430, d))
    for i, (name, hexv) in enumerate(d["palette"]):
        cx, cy = 160 + (i % 3) * 300, 470 + (i // 3) * 290
        parts += [f'<rect x="{cx}" y="{cy}" width="260" height="190" rx="14" fill="{hexv}" stroke="{mute}" stroke-opacity="0.35" stroke-width="2"/>',
                  f'<text x="{cx}" y="{cy + 232}" font-family="sans-serif" font-size="30" fill="{ink}">{escape(name)}</text>',
                  f'<text x="{cx}" y="{cy + 266}" font-family="monospace" font-size="26" fill="{mute}">{hexv}</text>']
    # background study
    parts.append(_label("Background study", 1100, 430, d))
    parts.append(_study(direction, d, 1100, 470, 2580, 1090))
    # icons
    parts.append(_label("Icons: gateway, server, station", 160, 1110, d))
    for i, kind in enumerate(("gateway", "server", "station")):
        parts.append(_icon(kind, d, 160 + i * 290, 1160))
    # state glyphs
    parts.append(_label("State glyphs: shape, not colour", 160, 1700, d))
    parts += [_glyph("locked", d, 160, 1740, 2.2), _glyph("holdover", d, 560, 1740, 2.2),
              f'<text x="160" y="1990" font-family="sans-serif" font-size="30" fill="{ink}">Time locked</text>',
              f'<text x="560" y="1990" font-family="sans-serif" font-size="30" fill="{ink}">Holdover</text>']
    # type sample
    parts.append(_label("Type: stand-in fonts", 1100, 1700, d))
    parts += [f'<text x="1100" y="1800" font-family="sans-serif" font-size="96" font-weight="600" fill="{ink}">Time authority</text>',
              f'<text x="1100" y="1880" font-family="sans-serif" font-size="46" fill="{ink}">Locked to the plant clock, offset 0.12 ms</text>',
              f'<text x="1100" y="1950" font-family="monospace" font-size="42" fill="{mute}">2026-12-13  14:07:22.481  UTC</text>',
              f'<text x="1100" y="2010" font-family="sans-serif" font-size="30" fill="{mute}">Every value carries two timestamps: when it happened and when the system knew.</text>',
              "</svg>"]
    return "\n".join(parts)
