"""Ten spacing samples of the wordmark text only (images/temp/_spacing/index.html, git-ignored).

The letters of 'temper' get closer step by step; 'OS' and the gap before it stay as they are.
Run: UV_PYTHON_DOWNLOADS=never uv run --offline --project images/tools python images/tools/build_spacing_review.py
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_review as B  # noqa: E402
from temperart.gen import letters  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "temp" / "_spacing"
PAIRS = [("t", "e"), ("e", "m"), ("m", "p"), ("p", "e"), ("e", "r")]
STEP, FLOOR = 0.8, 0.5


def gaps(i: int) -> dict:
    """temper at the chosen spacing (TS-10 of the last page, -6.3 between letters); only the gap between r and O changes."""
    g = dict(letters.PAIR)
    for p in PAIRS:
        g[p] = -6.3
    g[("r", "O")] = 13.0 if i == 0 else 12.0 - 2.0 * (i - 1)
    return g


def sample(i: int, mode: str) -> str:
    fg, bg = ("#dde2e7", "#20262c") if mode == "dark" else ("#2d3842", "#e3e7ea")
    g, w, cap = letters.text("temperOS", 120, fg, None, gaps(i))
    pad = 50
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 2 * pad:.1f} {cap + 2 * pad + 55:.1f}"><rect width="100%" height="100%" fill="{bg}"/>'
            f'<g transform="translate({pad} {pad + cap})">{g}</g></svg>')


def build() -> str:
    ids, parts = [], ['<section><h2 id="sec-sp">Where OS sits <small>TS-00 to TS-10</small></h2><p class="lead">The letters of <b>temper</b> are now at your chosen spacing. Only the gap between the <b>r</b> and the <b>O</b> changes. TS-00 is where OS was. TS-01 to TS-10 move OS closer to the r, a little more each time; by TS-08 the r and the O touch and in TS-09 and TS-10 they overlap. The numbers are gaps in lettering units: 0 is touching, a negative number is overlap. The shape of OS and the gap between O and S do not change.</p>']
    for i in range(0, 11):
        oid = f"TS-{i:02d}"
        ids.append(oid)
        g = gaps(i)
        cap = f"r to O {g[('r', 'O')]:.1f}; letters of temper -6.3; O to S 8.0"
        label = "reference: OS where it was" if i == 0 else f"OS closer to the r, step {i} of 10"
        tiles = "".join(f'<figure class="panel"><div class="art">{sample(i, m)}</div><figcaption><b>{oid}-{m[0].upper()}</b> <span class="muted">{m}</span></figcaption></figure>' for m in ("dark", "light"))
        parts.append(f'<article class="opt" id="{oid}" data-id="{oid}"><h3><span class="id">{oid}</span> {html.escape(label)}</h3><div class="panels">{tiles}</div><p class="muted" style="margin:8px 0 0">Gaps: {html.escape(cap)}</p>{B.notes(oid)}</article>')
    parts.append("</section>")
    page = B.PAGE.replace("%%BODY%%", "\n".join(parts)).replace("%%IDS%%", json.dumps(ids))
    page = page.replace("temperOS artwork review: options", "temperOS wordmark spacing samples")
    page = page.replace('<a href="#sec-ss">Screen savers</a><a href="#sec-pb">Progress bars</a><a href="#sec-ai">App icons</a><a href="#sec-wp">Wallpapers</a>', '<a href="#sec-sp">Samples</a>')
    page = page.replace("(for example <span class=\"id\">SS-02</span>), and each dark or light version adds a letter (SS-02-D, SS-02-L)", "(for example <span class=\"id\">TS-05</span>)")
    page = page.replace("tr-v-", "sp3-v-").replace("tr-n-", "sp3-n-")
    return page


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build(), encoding="utf-8")
    print(OUT / "index.html")
