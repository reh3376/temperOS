"""Step 6 icons (ART-6.2, ART-6.3): six tier icons and four core-agent icons on a 24-unit grid.

Outline style, round caps, one detail in the accent colour. svg(name, mode) is one icon; svg("sheet") is the review sheet.
Colours come from images/brand/palette.json: dark uses direction A, light uses direction C.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

THIRD_PARTY: list = []
MODES = {"dark": ("#dde2e7", "#e2c58c", "#20262c"), "light": ("#2d3842", "#a8895f", "#e3e7ea")}

TIERS = ["tier-edge-gateway", "tier-cell-server", "tier-plant-cluster", "tier-operator-station", "tier-engineering-station", "tier-enterprise"]
AGENTS = ["agent-time-authority", "agent-data-plane", "agent-governance", "agent-identity"]
LABELS = {
    "tier-edge-gateway": "Edge gateway", "tier-cell-server": "Line or cell server", "tier-plant-cluster": "Plant cluster",
    "tier-operator-station": "Operator station", "tier-engineering-station": "Engineering station", "tier-enterprise": "Enterprise",
    "agent-time-authority": "Time authority", "agent-data-plane": "Data plane", "agent-governance": "Governance", "agent-identity": "Identity",
}


def body(name: str, mode: str) -> str:
    m, a, _ = MODES[mode]
    s = f'fill="none" stroke="{m}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    t = f'fill="none" stroke="{a}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    f = f'fill="{a}"'
    d = {
        "tier-edge-gateway": f'<rect x="3" y="13" width="18" height="7" rx="2" {s}/><circle cx="7.5" cy="16.5" r="1" {f}/><circle cx="11" cy="16.5" r="1" {f}/><path d="M16 13 V8 M12.8 6.2 A4 4 0 0 1 19.2 6.2" {t}/>',
        "tier-cell-server": f'<rect x="4" y="3.5" width="16" height="5" rx="1.5" {s}/><rect x="4" y="9.5" width="16" height="5" rx="1.5" {s}/><rect x="4" y="15.5" width="16" height="5" rx="1.5" {s}/><circle cx="16.5" cy="6" r="0.9" {f}/><circle cx="16.5" cy="12" r="0.9" {f}/><circle cx="16.5" cy="18" r="0.9" {f}/>',
        "tier-plant-cluster": f'<path d="M12 8 L6 15 M12 8 L18 15 M9 17.5 H15" {t}/><rect x="9" y="3" width="6" height="5" rx="1.2" {s}/><rect x="3" y="15" width="6" height="5" rx="1.2" {s}/><rect x="15" y="15" width="6" height="5" rx="1.2" {s}/>',
        "tier-operator-station": f'<rect x="3" y="4" width="18" height="12" rx="1.8" {s}/><path d="M9 20 H15 M12 16 V20" {s}/><rect x="6.5" y="7.5" width="11" height="5" rx="0.8" fill="{a}" opacity="0.9"/>',
        "tier-engineering-station": f'<rect x="3" y="4" width="18" height="12" rx="1.8" {s}/><path d="M9 20 H15 M12 16 V20" {s}/><path d="M9.5 8 L7 10 L9.5 12 M14.5 8 L17 10 L14.5 12" {t}/>',
        "tier-enterprise": f'<rect x="5" y="3.5" width="14" height="17" rx="1.5" {s}/><path d="M9 8 H9.01 M12 8 H12.01 M15 8 H15.01 M9 12 H9.01 M12 12 H12.01 M15 12 H15.01" {t}/><path d="M10.5 20.5 V16.5 H13.5 V20.5" {s}/>',
        "agent-time-authority": f'<circle cx="12" cy="12" r="8.5" {s}/><path d="M12 7 V12 L15.5 14" {t}/>',
        "agent-data-plane": f'<path d="M12 4 L20 8 L12 12 L4 8 Z" {s}/><path d="M4 12 L12 16 L20 12" {s}/><path d="M4 16 L12 20 L20 16" {t}/>',
        "agent-governance": f'<rect x="5" y="3.5" width="14" height="17" rx="1.8" {s}/><path d="M8.5 8 H15.5 M8.5 11 H13" {s}/><circle cx="14.5" cy="16" r="2.2" {t}/>',
        "agent-identity": f'<circle cx="8" cy="12" r="3.6" {s}/><path d="M11.6 12 H21 M17.5 12 V15.5 M20.5 12 V14.5" {t}/>',
    }
    return d[name]


def icon(name: str, mode: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">{body(name, mode)}</svg>'


def sheet() -> str:
    W, H = 3840, 2160
    names = TIERS + AGENTS
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', f'<rect width="{W}" height="{H}" fill="#f4f5f6"/>',
         '<text x="160" y="220" font-family="sans-serif" font-size="100" font-weight="600" fill="#1f2830">Tier and core-agent icons</text>',
         '<text x="160" y="290" font-family="sans-serif" font-size="42" fill="#5d6c77">Six tiers, then four core agents. Outline style, one accent detail. Dark uses direction A, light uses direction C. Small sizes: 48, 32, 24, 16 px.</text>']
    for mi, mode in enumerate(("dark", "light")):
        bg = MODES[mode][2]
        y0 = 380 + mi * 880
        for i, n in enumerate(names):
            x = 160 + (i % 5) * 700
            y = y0 + (i // 5) * 410
            p.append(f'<rect x="{x}" y="{y}" width="640" height="370" rx="24" fill="{bg}"/>')
            p.append(f'<g transform="translate({x + 40} {y + 40}) scale(10)">{body(n, mode)}</g>')
            for j, s in enumerate((48, 32, 24, 16)):
                p.append(f'<g transform="translate({x + 330 + j * 70} {y + 60}) scale({s / 24:.3f})">{body(n, mode)}</g>')
            p.append(f'<text x="{x + 40}" y="{y + 335}" font-family="sans-serif" font-size="30" fill="{MODES[mode][0]}">{escape(LABELS[n])}</text>')
    p.append("</svg>")
    return "\n".join(p)


def svg(name: str = "sheet", mode: str = "dark") -> str:
    return sheet() if name == "sheet" else icon(name, mode)
