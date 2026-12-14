"""One page showing every approved image in images/ (SVG masters, inline): images/temp/_catalogue/index.html, git-ignored.

Run: UV_PYTHON_DOWNLOADS=never uv run --offline --project images/tools python images/tools/build_catalogue.py
"""

from __future__ import annotations

import html
import re
from pathlib import Path

IMG = Path(__file__).resolve().parents[1]
OUT = IMG / "temp" / "_catalogue"

SECTIONS = [
    ("brand", "Brand: mark, wordmark and logos", ["brand"], "ART-2"),
    ("boot", "Boot", ["boot"], "ART-3"),
    ("desk", "Desktop: wallpapers, login and progress bars", ["desktop"], "ART-4, ART-9"),
    ("kiosk", "Operator kiosk", ["kiosk"], "ART-5"),
    ("icons", "Icons: platform state and hierarchy, tiers, agents, distributor, generic applications", ["icons"], "ART-5, ART-6, ART-9"),
    ("web", "Web and repository", ["web"], "ART-7"),
    ("saver", "Screen savers", ["screensaver"], "ART-8, ART-9"),
]
n_uid = 0


def inline(path: Path) -> tuple[str, float, float]:
    global n_uid
    n_uid += 1
    uid = f"c{n_uid}"
    t = path.read_text(encoding="utf-8")
    for i in set(re.findall(r'\bid="([^"]+)"', t)):
        t = t.replace(f'id="{i}"', f'id="{uid}-{i}"').replace(f"url(#{i})", f"url(#{uid}-{i})")
    m = re.search(r'viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"', t)
    w, h = (float(m.group(1)), float(m.group(2))) if m else (64.0, 64.0)
    t = re.sub(r'\s(width|height)="[\d.]+"', "", t, count=2)
    return t, w, h


def key(p: Path) -> str:
    s = p.stem
    s = re.sub(r"-symbolic$", "", s)
    s = re.sub(r"-still$", "", s)
    s = re.sub(r"-(\d+x\d+)$", "", s)
    s = re.sub(r"-(dark|light|mono)$", "", s)
    s = re.sub(r"^(wallpaper|saver|login|appicon|progress|mark|lockup|tier|agent)-", r"\1 ", s)
    return s


def bg_class(p: Path, text: str) -> str:
    n = p.name
    if "symbolic" in n or "-light" in n or "-mono" in n:
        return "tl"
    if "-dark" in n:
        return "td"
    return "tl"


def tile(p: Path) -> str:
    svg, w, h = inline(p)
    rel = p.relative_to(IMG).as_posix()
    small = max(w, h) <= 64 and 0.8 <= w / h <= 1.25
    cls = "icon" if small else "art"
    anim = ' data-anim="1"' if "<animate" in svg else ""
    ar = f' style="aspect-ratio:{w:g}/{h:g}"' if not small else ""
    return (f'<figure class="tile {cls} {"" if small else "wide"}" data-name="{html.escape(rel)}"{anim}><div class="pic {bg_class(p, svg)}"{ar}>{svg}</div>'
            f'<figcaption>{html.escape(p.name)}</figcaption></figure>')


def build() -> str:
    body, nav, total = [], [], 0
    for sid, title, dirs, refs in SECTIONS:
        files = sorted(p for d in dirs for p in (IMG / d).rglob("*.svg"))
        groups: dict[str, list[Path]] = {}
        for p in files:
            sub = p.parent.relative_to(IMG).as_posix()
            groups.setdefault(f"{sub}|{key(p)}", []).append(p)
        total += len(files)
        nav.append(f'<a href="#{sid}">{html.escape(title.split(":")[0])}</a>')
        cards = []
        for k, ps in groups.items():
            sub, name = k.split("|", 1)
            cards.append(f'<article class="grp" data-text="{html.escape((sub + " " + name).lower())}"><h3>{html.escape(name)} <span class="muted">{html.escape(sub)}, {len(ps)} files</span></h3>'
                         f'<div class="tiles">{"".join(tile(p) for p in ps)}</div></article>')
        body.append(f'<section id="{sid}"><h2>{html.escape(title)} <small>{len(files)} files, {html.escape(refs)}</small></h2>{"".join(cards)}</section>')
    held = ('<section id="held"><h2>Not made yet <small>held</small></h2><p class="lead">Boot progress still and installer art (ART-3.2, ART-3.3) wait on the boot-stack decision. '
            'Icons for specific programs wait on the programs. Nothing here is published before trademark clearance.</p></section>')
    return (PAGE.replace("%%NAV%%", "".join(nav)).replace("%%BODY%%", "".join(body) + held).replace("%%TOTAL%%", str(total)))


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>temperOS artwork: everything approved</title>
<meta name="claude:search" content="A catalogue of all approved artwork so far for an operating system project: logo, wordmark, boot art, wallpapers, login and kiosk screens, progress bars, icons of every kind, web art and screen savers, each shown at its master size with its file name. Dark interface, a gallery or style guide, with a filter box and click to enlarge.">
<style>
:root{color-scheme:dark;--bg:#14181c;--card:#1c2227;--line:#2c353d;--ink:#e4e8ec;--mute:#8c97a2;--acc:#e2c58c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
header{position:sticky;top:0;z-index:5;background:#14181cf2;border-bottom:1px solid var(--line);padding:10px 24px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header b{font-size:16px}nav a{color:var(--mute);text-decoration:none;margin-right:12px}nav a:hover{color:var(--ink)}
input{background:#12161a;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px 10px;font:inherit;min-width:200px}
main{max-width:1500px;margin:0 auto;padding:8px 24px 80px}h2{font-size:24px;margin:44px 0 12px;border-bottom:1px solid var(--line);padding-bottom:8px}h2 small{color:var(--mute);font-weight:400;font-size:14px;margin-left:8px}
h3{font-size:15px;margin:0 0 10px}.muted{color:var(--mute);font-weight:400;font-size:13px}.lead{color:var(--mute);max-width:820px}
.grp{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 14px}.tiles{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start}
.tile{margin:0}.tile figcaption{font-size:11px;color:var(--mute);margin-top:4px;word-break:break-all;max-width:240px}
.pic{border-radius:8px;overflow:hidden;line-height:0;border:1px solid var(--line)}.td{background:#20262c}.tl{background:#e3e7ea}
.icon .pic{width:92px;height:92px;padding:10px}.icon .pic svg{width:100%;height:100%}.art{width:300px}.art .pic svg{width:100%;height:100%;display:block}.art figcaption{max-width:300px}
.art.wide .pic{cursor:zoom-in}.icon .pic{cursor:zoom-in}
#lb{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;z-index:20;cursor:zoom-out;padding:20px}#lb.on{display:flex}#lb div{width:min(94vw,1500px);max-height:94vh}#lb svg{width:100%;height:auto;max-height:90vh;display:block;border-radius:10px}#lb .big svg{max-width:440px;margin:auto}
.hide{display:none!important}
@media(max-width:700px){.art{width:100%}}
</style></head><body>
<header><b>temperOS artwork: everything approved</b><nav>%%NAV%%<a href="#held">Not made yet</a></nav><input id="q" type="search" placeholder="Filter by name, e.g. wallpaper or tier"><span class="muted">%%TOTAL%% images</span></header>
<main>%%BODY%%</main>
<div id="lb"><div></div></div>
<script>
(function(){
var q=document.getElementById('q');q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();document.querySelectorAll('.grp').forEach(function(g){g.classList.toggle('hide',v&&g.dataset.text.indexOf(v)<0);});});
var lb=document.getElementById('lb');document.querySelectorAll('.pic').forEach(function(p){p.addEventListener('click',function(){var d=lb.firstChild;d.className=p.parentNode.classList.contains('icon')?'big':'';d.innerHTML=p.innerHTML;lb.classList.add('on');});});
lb.addEventListener('click',function(){lb.classList.remove('on');lb.firstChild.innerHTML='';});document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.click();});
/* animated files play only while on screen */
var an=document.querySelectorAll('[data-anim] svg');
function pause(s){try{s.pauseAnimations();}catch(e){}}
an.forEach(pause);
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){try{e.isIntersecting?e.target.unpauseAnimations():e.target.pauseAnimations();}catch(x){}});},{rootMargin:'100px'});an.forEach(function(s){io.observe(s);});}else{an.forEach(function(s){try{s.unpauseAnimations();}catch(e){}});}
})();
</script></body></html>
"""

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build(), encoding="utf-8")
    print(OUT / "index.html", (OUT / "index.html").stat().st_size)
