"""Generic application icons (ART-9.3): twelve neutral icons on a 24-unit grid, for programs that have no icon of their own.

Same outline style as the tier icons: round caps, one accent detail. svg(name, mode) is one icon.
"""

from __future__ import annotations

from .icons import MODES

THIRD_PARTY: list = []
NAMES = ["generic-document", "generic-chart", "generic-settings", "generic-terminal", "generic-folder", "generic-database",
         "generic-calendar", "generic-notebook", "generic-tool", "generic-package", "generic-network", "generic-form"]
LABELS = {n: n.replace("generic-", "").capitalize() for n in NAMES}


def body(name: str, mode: str) -> str:
    m, a, _ = MODES[mode]
    s = f'fill="none" stroke="{m}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    t = f'fill="none" stroke="{a}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    f = f'fill="{a}"'
    d = {
        "generic-document": f'<path d="M6 3.5 H14 L19 8.5 V20.5 H6 Z" {s}/><path d="M14 3.5 V8.5 H19" {s}/><path d="M9 13 H16 M9 16.5 H14" {t}/>',
        "generic-chart": f'<path d="M4 4 V20 H20" {s}/><path d="M7.5 16 L11 11.5 L14 14 L19 7.5" {t}/>',
        "generic-settings": f'<circle cx="12" cy="12" r="3.2" {t}/><path d="M12 3 V5.8 M12 18.2 V21 M3 12 H5.8 M18.2 12 H21 M5.6 5.6 L7.6 7.6 M16.4 16.4 L18.4 18.4 M18.4 5.6 L16.4 7.6 M7.6 16.4 L5.6 18.4" {s}/>',
        "generic-terminal": f'<rect x="3" y="4.5" width="18" height="15" rx="2" {s}/><path d="M7 10 L10 12.5 L7 15" {t}/><path d="M12.5 15 H16.5" {s}/>',
        "generic-folder": f'<path d="M3 7 Q3 5.5 4.5 5.5 H9.5 L11.5 8 H19.5 Q21 8 21 9.5 V17.5 Q21 19 19.5 19 H4.5 Q3 19 3 17.5 Z" {s}/><path d="M3 11.5 H21" {t}/>',
        "generic-database": f'<ellipse cx="12" cy="6.5" rx="7" ry="2.8" {s}/><path d="M5 6.5 V17.5 C5 19 8 20.3 12 20.3 C16 20.3 19 19 19 17.5 V6.5" {s}/><path d="M5 12 C5 13.5 8 14.8 12 14.8 C16 14.8 19 13.5 19 12" {t}/>',
        "generic-calendar": f'<rect x="3.5" y="5" width="17" height="15" rx="2" {s}/><path d="M3.5 10 H20.5 M8 3 V6.5 M16 3 V6.5" {s}/><circle cx="8.5" cy="14" r="1" {f}/><circle cx="12" cy="14" r="1" {f}/><circle cx="15.5" cy="14" r="1" {f}/>',
        "generic-notebook": f'<rect x="5.5" y="3.5" width="13" height="17" rx="1.8" {s}/><path d="M9 3.5 V20.5" {s}/><path d="M12 8 H16 M12 11.5 H16" {t}/>',
        "generic-tool": f'<rect x="-1.7" y="0" width="3.4" height="12.5" rx="1.7" transform="translate(8.6 9.6) rotate(30)" {s}/><rect x="-1.7" y="0" width="3.4" height="12.5" rx="1.7" transform="translate(11.8 9.6) rotate(-14)" {s}/><circle cx="14.2" cy="6" r="3" {t}/><circle cx="14.2" cy="6" r="0.9" {f}/><path d="M17.2 6 H19.2" {t}/><ellipse cx="20.2" cy="6" rx="1.1" ry="2.3" {t}/><path d="M8.6 9.2 C8.2 7 9.4 5.8 11.4 5.9" {s}/>',
        "generic-package": f'<path d="M12 3.5 L20 7.5 V16.5 L12 20.5 L4 16.5 V7.5 Z" {s}/><path d="M4 7.5 L12 11.5 L20 7.5 M12 11.5 V20.5" {s}/><path d="M8 5.5 L16 9.5" {t}/>',
        "generic-network": f'<circle cx="12" cy="5.5" r="2.2" {s}/><circle cx="5.5" cy="18" r="2.2" {s}/><circle cx="18.5" cy="18" r="2.2" {s}/><path d="M11 7.5 L6.5 16 M13 7.5 L17.5 16 M8 18 H16" {t}/>',
        "generic-form": f'<rect x="5" y="4.5" width="14" height="16" rx="2" {s}/><path d="M9 3.5 H15 V6.5 H9 Z" {s}/><path d="M8.5 12 L10.5 14 L14 10.5" {t}/><path d="M8.5 17.5 H15.5" {s}/>',
    }
    return d[name]


def svg(name: str = "generic-document", mode: str = "dark") -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">{body(name, mode)}</svg>'
