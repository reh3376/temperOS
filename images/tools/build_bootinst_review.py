"""Review page for boot progress and installer art (ART-3.2, ART-3.3): images/temp/_bootinst-review/index.html (git-ignored)."""

from __future__ import annotations

import base64
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_review as B  # noqa: E402

TEMP = Path(__file__).resolve().parents[1] / "temp"
OUT = TEMP / "_bootinst-review"

# (id, candidate, option, idea, faults)
BOOT = [
    ("BP-01", 2, 1, "Twin traces: a four-step staircase in the mark's language grows under the mark. The ink trace draws ahead and the accent trace follows a little behind, as in the mark.",
     "About twice the width of the mark, a little heavy at 1024x768."),
    ("BP-02", 1, 1, "Twin rails: two thin rails under the mark, the lower one shifted right like the mark's lower trace. A short segment runs along each, the lower one half a second behind.",
     "The most conventional and the safest. Fine at small sizes."),
    ("BP-03", 3, 2, "The mark is the progress bar: its lower trace is a faint track that fills along its own stepped path. The mark stays whole.",
     "The faint track looks a little muddy in dark."),
    ("BP-04", 3, 1, "One hairline rail under the mark and a soft accent glider that crosses it, over and over.",
     "The glider is faint at 1024x768."),
]
INST = [
    ("IN-01", 2, 1, "A stepped circuit with nodes: an open ring is the current step, a solid check is done, and a cut line with a dashed remainder and a triangle is the error.",
     "The mark jumps from the centre (welcome) to a small corner (the other states), and the background is a gradient, not flat. The banner is an up-and-down wave."),
    ("IN-02", 1, 2, "The mark's two traces continue as a ten-step rising staircase. The error cuts both traces with a diagonal slash, the same shape as the approved cut-off state glyph.",
     "The composition leans left with an empty lower half. Its banner is the best of the nine."),
    ("IN-03", 1, 1, "Strata: a core slab with four role layers, each stepped right like the mark. In the error one layer is hatched, tilted and slipped out of line.",
     "The dashed outlines on the welcome slide are very faint. A little busy."),
    ("IN-04", 3, 1, "The mark's two traces run on as hairlines to the screen edges. Installing: the accent line runs toward an empty ring; done: it reaches the ring with a check; error: the line snaps.",
     "Only a small area changes between welcome, installing and done. The check circle is small."),
]


def uri(p: Path) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(p.read_bytes()).decode()


def fig(p: Path, label: str, bg: str) -> str:
    return (f'<figure class="panel" style="margin:0"><div class="art" style="background:{bg};line-height:0;border-radius:8px;overflow:hidden"><img src="{uri(p)}" style="width:100%;display:block" alt=""></div>'
            f'<figcaption class="muted">{html.escape(label)}</figcaption></figure>')


def card(oid, cand, k, idea, faults, kind):
    d = TEMP / f"step-3-arena-{cand}"
    panels = []
    for mode, bg in (("dark", "#20262c"), ("light", "#e3e7ea")):
        if kind == "bp":
            panels.append(fig(d / f"bp{k}-{mode}-loop.svg", f"{mode}, looping", bg))
            panels.append(fig(d / f"bp{k}-{mode}-still-1024x768.svg", f"{mode}, still at 60%, 1024x768", bg))
        else:
            for s in ("banner", "welcome", "installing", "done", "error"):
                panels.append(fig(d / f"in{k}-{mode}-{s}.svg", f"{mode} {s}", bg))
    return (f'<article class="opt" id="{oid}" data-id="{oid}"><h3><span class="id">{oid}</span> {html.escape(idea)}</h3>'
            f'<p class="muted" style="margin:0 0 8px">What to watch for: {html.escape(faults)}</p><div class="panels" style="grid-template-columns:repeat(auto-fill,minmax(300px,1fr))">{"".join(panels)}</div>{B.notes(oid)}</article>')


def build() -> str:
    ids, parts = [], []
    parts.append('<section><h2 id="sec-bp">Boot progress <small>BP-01 to BP-04 (ART-3.2)</small></h2><p class="lead">What shows under the mark while the system starts. In every option the mark sits exactly where the approved splash puts it, so the splash hands over without a jump. The loops play on this page. The stills show about 60%. Whether the boot stack can play an animated file is not decided, so every option also has stills.</p>')
    for oid, c, k, idea, faults in BOOT:
        ids.append(oid)
        parts.append(card(oid, c, k, idea, faults, "bp"))
    parts.append("</section>")
    parts.append('<section><h2 id="sec-in">Installer art <small>IN-01 to IN-04 (ART-3.3)</small></h2><p class="lead">A banner and four slides for each option: welcome, installing, done and error. There are no words or letters, because the wording is not decided. Done and error must be told apart by shape and not by colour.</p>')
    for oid, c, k, idea, faults in INST:
        ids.append(oid)
        parts.append(card(oid, c, k, idea, faults, "in"))
    parts.append("</section>")
    page = B.PAGE.replace("%%BODY%%", "\n".join(parts)).replace("%%IDS%%", json.dumps(ids))
    page = page.replace("temperOS artwork review: options", "temperOS boot progress and installer art")
    page = page.replace('<a href="#sec-ss">Screen savers</a><a href="#sec-pb">Progress bars</a><a href="#sec-ai">App icons</a><a href="#sec-wp">Wallpapers</a>', '<a href="#sec-bp">Boot progress</a><a href="#sec-in">Installer</a>')
    return page.replace("tr-v-", "bi-v-").replace("tr-n-", "bi-n-")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build(), encoding="utf-8")
    print(OUT / "index.html", (OUT / "index.html").stat().st_size)
