"""Review page for every logo and icon filed so far (images/temp/_brand-review/index.html, git-ignored).

One card per ID: BR (brand and large art), TI (tier icons), AG (agent icons), ST (state glyphs). Reuses the page shell of build_review.py.
Run: UV_PYTHON_DOWNLOADS=never uv run --offline --project images/tools python images/tools/build_brand_review.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_review as B  # noqa: E402

IMG = Path(__file__).resolve().parents[1]
OUT = IMG / "temp" / "_brand-review"
REV = IMG / "temp" / "step-10-revisions"
n = 0


def svg(path: Path, uid: str, sized: bool = True) -> str:
    t = path.read_text(encoding="utf-8")
    for i in set(re.findall(r'\bid="([^"]+)"', t)):
        t = t.replace(f'id="{i}"', f'id="{uid}-{i}"').replace(f"url(#{i})", f"url(#{uid}-{i})")
    return re.sub(r'\s(width|height)="[\d.]+"', "", t, count=2)


def tile(path: Path, label: str, big: str = "", small=(48, 32, 16)) -> str:
    global n
    n += 1
    t = path.read_text(encoding="utf-8")
    name = path.name
    if "symbolic" in name or "-light" in name:
        bg = "tile-l"
    elif "-dark" in name or "symbolic" in name:
        bg = "tile-d"
    elif re.search(r'(#fff\b|#ffffff|white)', t, re.I) and not re.search(r'#000|black', t, re.I):
        bg = "tile-d"
    else:
        bg = "tile-l"
    wide = big == "wide"
    main = f'<span class="{"bigw" if wide else "big2"}">{svg(path, f"x{n}a")}</span>'
    row = "" if wide or not small else '<span class="row">' + "".join(f'<span class="sz" style="width:{s}px;height:{s}px">{svg(path, f"x{n}s{s}")}</span>' for s in small) + "</span>"
    return f'<div class="tile {bg}">{main}{row}<i>{html.escape(label)}</i></div>'


def card(oid: str, title: str, tiles: str, cls: str = "") -> str:
    return (f'<article class="opt {cls}" id="{oid}" data-id="{oid}"><h3><span class="id">{oid}</span> {html.escape(title)}</h3>'
            f'<div class="tgrid">{tiles}</div>{B.notes(oid)}</article>')


def nice(stem: str) -> str:
    return stem.replace("-", " ")


def build() -> str:
    ids, parts = [], []
    def add(oid, title, files, big="", small=(48, 32, 16)):
        ids.append(oid)
        parts.append(card(oid, title, "".join(tile(f, f.stem, big, small) for f in files)))

    def rev(*names):
        return [REV / n for n in names]

    def addr(oid, title, files, big="", small=(48, 32, 16)):
        add(oid, "REVISED: " + title, files, big, small)

    parts.append('<section><h2 id="sec-br">The temperOS mark, wordmark, logos and large art <small>BR-01 to BR-10</small></h2><p class="lead">Round 5. Notes are cleared again. The five wordmark items (BR-02, 03, 04, 09, 10) are rebuilt with the TS-10 spacing you chose: the letters of temper overlapping, and OS moved up to the r. Everything else is as approved in round 4.</p>')
    b = IMG / "brand"
    add("BR-01", "The temperOS mark (the icon): dark, light, one colour, one colour symbolic", sorted((b / "mark").glob("mark-*.svg")))
    addr("BR-02", "The wordmark: dark, light, one colour", rev("wordmark-dark.svg", "wordmark-light.svg", "wordmark-mono.svg"), "wide")
    addr("BR-03", "Horizontal logo (mark beside the name)", rev("lockup-horizontal-dark.svg", "lockup-horizontal-light.svg", "lockup-horizontal-mono.svg"), "wide")
    addr("BR-04", "Stacked logo (mark above the name)", rev("lockup-stacked-dark.svg", "lockup-stacked-light.svg", "lockup-stacked-mono.svg"))
    addr("BR-05", "Distributor logo: dark and light as approved; the one-colour version is rebuilt without the background tile", [IMG / "icons/distributor/distributor-logo-dark.svg", IMG / "icons/distributor/distributor-logo-light.svg", REV / "distributor-logo-dark-symbolic.svg"])
    add("BR-06", "Favicon", [IMG / "web/favicon.svg"])
    add("BR-07", "Apple touch icon", [IMG / "web/apple-touch-icon.svg"])
    add("BR-08", "Boot splash", [IMG / "boot/boot-splash-1920x1080.svg"], "wide")
    addr("BR-09", "Social card", rev("social-card.svg"), "wide")
    addr("BR-10", "Repository banner", rev("repo-banner.svg"), "wide")
    parts.append("</section>")
    parts.append('<section><h2 id="sec-ti">Tier icons <small>TI-01 to TI-06</small></h2><p class="lead">Server tiers: edge, area, site (the plant cluster, as a hub and spokes) and enterprise.</p>')
    addr("TI-01", "enterprise, with tOS (lowercase t at 60 % of the height of OS)", rev("tier-enterprise-dark.svg", "tier-enterprise-light.svg", "tier-enterprise-dark-symbolic.svg"))
    addr("TI-02", "plant cluster, hub and spokes", rev("tier-plant-cluster-dark.svg", "tier-plant-cluster-light.svg", "tier-plant-cluster-dark-symbolic.svg"))
    addr("TI-03", "area server (replaces the cell server)", rev("tier-area-server-dark.svg", "tier-area-server-light.svg", "tier-area-server-dark-symbolic.svg"))
    for i, key in enumerate(["edge-gateway", "operator-station", "engineering-station"], 4):
        add(f"TI-{i:02d}", nice(key), sorted((IMG / "icons/tiers").glob(f"tier-{key}-*.svg")))
    parts.append("</section>")
    parts.append('<section><h2 id="sec-ag">Core-agent icons <small>AG-01 to AG-04</small></h2>')
    for i, key in enumerate(["data-plane", "governance", "identity", "time-authority"], 1):
        if key in ("governance", "identity"):
            addr(f"AG-{i:02d}", nice(key), rev(f"agent-{key}-dark.svg", f"agent-{key}-light.svg", f"agent-{key}-dark-symbolic.svg"))
        else:
            add(f"AG-{i:02d}", nice(key), sorted((IMG / "icons/agents").glob(f"agent-{key}-*.svg")))
    parts.append("</section>")
    parts.append('<section><h2 id="sec-hi">Hierarchy levels <small>HI-01 to HI-10</small></h2><p class="lead">HI-01 to HI-04 and HI-07 to HI-10 are now one icon made of four shapes: a triangle (enterprise), two circles (sites), three squares (areas) and one bar (line). The filled shape names the level. A filled star in the top right marks the top level. Cell and device are unchanged. These replace ST-01 to ST-03.</p>')
    for i, key in enumerate(["enterprise", "site", "area", "line", "cell", "device"], 1):
        addr(f"HI-{i:02d}", key, rev(f"isa-{key}.svg", f"isa-{key}-symbolic.svg"))
    for i, key in enumerate(["enterprise", "site", "area", "line"], 7):
        addr(f"HI-{i:02d}", f"{key}, top level", rev(f"isa-{key}-top.svg", f"isa-{key}-top-symbolic.svg"))
    parts.append("</section>")
    parts.append('<section><h2 id="sec-st">Platform-state glyphs <small>ST-04 to ST-18</small></h2><p class="lead">ST-01 to ST-03 became the hierarchy levels above. Only ST-16 changed this round: rolled back now points right.</p>')
    glyphs = [p for p in sorted((IMG / "icons/state").glob("*.svg")) if "symbolic" not in p.name and not p.name.startswith("dur-")]
    changed = {"upd-rolled-back"}
    for i, g in enumerate(glyphs, 4):
        if g.stem in changed:
            addr(f"ST-{i:02d}", nice(g.stem), rev(g.name, g.stem + "-symbolic.svg"))
        else:
            sym = g.with_name(g.stem + "-symbolic.svg")
            r0 = REV / g.name
            if r0.exists():
                add(f"ST-{i:02d}", nice(g.stem), [r0] + ([REV / sym.name] if (REV / sym.name).exists() else []))
            else:
                add(f"ST-{i:02d}", nice(g.stem), [g] + ([sym] if sym.exists() else []))
    parts.append("</section>")
    page = B.PAGE.replace("%%BODY%%", "\n".join(parts)).replace("%%IDS%%", json.dumps(ids))
    page = page.replace("temperOS artwork review: options", "temperOS logos and icons: review")
    page = page.replace('<a href="#sec-ss">Screen savers</a><a href="#sec-pb">Progress bars</a><a href="#sec-ai">App icons</a><a href="#sec-wp">Wallpapers</a>',
                        '<a href="#sec-br">Mark and logos</a><a href="#sec-ti">Tiers</a><a href="#sec-ag">Agents</a><a href="#sec-hi">Hierarchy</a><a href="#sec-st">States</a>')
    page = page.replace("for example <span class=\"id\">SS-02</span>), and each dark or light version adds a letter (SS-02-D, SS-02-L)", "for example <span class=\"id\">BR-01</span>)")
    page = page.replace("</style>", ".tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.big2 svg{width:140px;height:140px}.bigw svg{width:100%;height:auto;max-height:160px}.tile{min-width:0}.tile .bigw{width:100%}</style>")
    page = page.replace("tr-v-", "r5-v-").replace("tr-n-", "r5-n-")
    return page


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build(), encoding="utf-8")
    print(OUT / "index.html", (OUT / "index.html").stat().st_size)
