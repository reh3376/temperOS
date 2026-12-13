"""Builds the single-page review of the step 9 options (images/temp/step-9-additions/_review/index.html).

Reads the registered SVGs in images/temp/step-9-additions, gives every inline SVG its own ids, and writes one HTML page:
each option has its ID, its dark and light versions, animation controls, a notes box and a Keep / Change / Drop choice.
Run: UV_PYTHON_DOWNLOADS=never uv run --offline --project images/tools python images/tools/build_review.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "images" / "temp" / "step-9-additions"
OUT = SRC / "_review"

SS = [("SS-01", "feed-hex", "Feed tank, pump and heat exchanger into a fermenter. 15 s transfer; agitator starts at the blade midpoint; temperature gauges at the heat exchanger"),
      ("SS-02", "cip", "Clean-in-place circuit. 15 s supply tanks through the spray ball, 15 s pump-out into the small tank, which overflows to a drain"),
      ("SS-03", "reactor", "Transfer and overflow circuit. 28 s: fill, overflow through the heat exchanger at 30 %, return pump, all back in the top tank"),
      ("SS-04", "filling", "Bottle filling line. Fill three, cap three, step the conveyor three places; one minute, then redraw")]
PB = [("PB-01", "standard", "Standard bars: the top bar is the whole job, the bottom bar is each file"), ("PB-02", "traces", "Two traces: the step trace, the second lagging the first"),
      ("PB-03", "tempering", "Tempering rails: same behaviour as PB-01, filled with the tempering gradient"), ("PB-04", "strata", "Strata: six bars, bottom up; bar n fills in 2 to the n seconds and repeats; all reset at 64 s")]
AI = [("AI-%02d" % (i + 1), n) for i, n in enumerate(["generic-document", "generic-chart", "generic-settings", "generic-terminal", "generic-folder", "generic-database",
                                                       "generic-calendar", "generic-notebook", "generic-tool", "generic-package", "generic-network", "generic-form"])]
WP = [("WP-03", "blocks", "Blocks: flat plant silhouette, the simplest"), ("WP-04", "piperun", "Pipe run: a serpentine pipe bundle with valves"),
      ("WP-05", "tanks", "Tanks: a row of storage tanks with ladders and a pipe header"), ("WP-06", "skyline", "Skyline: three layers of plant silhouettes"),
      ("WP-07", "pid", "P&ID sheet: four process units on a drawing sheet, the most intricate"), ("WP-08", "timeline", "Batch timeline: two timestamps, phases, setpoint")]


def read(name: str, uid: str) -> str:
    text = (SRC / name).read_text(encoding="utf-8")
    ids = set(re.findall(r'\bid="([^"]+)"', text))
    for i in ids:
        text = text.replace(f'id="{i}"', f'id="{uid}-{i}"').replace(f"url(#{i})", f"url(#{uid}-{i})")
    return re.sub(r'\s(width|height)="[\d.]+"', "", text, count=2)


def panel(label: str, svg: str, kind: str, extra: str = "") -> str:
    return f'<figure class="panel"><div class="art {kind}">{svg}</div><figcaption><b>{label}</b>{extra}</figcaption></figure>'


def notes(oid: str) -> str:
    return (f'<div class="notes"><div class="verdict" data-id="{oid}"><label><input type="radio" name="v-{oid}" value="Keep"> Keep</label>'
            f'<label><input type="radio" name="v-{oid}" value="Change"> Change</label><label><input type="radio" name="v-{oid}" value="Drop"> Drop</label></div>'
            f'<textarea data-id="{oid}" rows="2" placeholder="Notes on {oid}: comments, suggestions, changes"></textarea></div>')


def card(oid: str, title: str, panels: str, animated: str = "") -> str:
    return f'<article class="opt" id="{oid}" data-id="{oid}" data-anim="{animated}"><h3><span class="id">{oid}</span> {html.escape(title)}</h3><div class="panels">{panels}</div>{notes(oid)}</article>'


def build() -> str:
    parts = []
    ids = []
    parts.append('<section><h2 id="sec-ss">Screen savers: slow redraws <small>SS-01 to SS-04</small></h2><p class="lead">Each one draws its diagram line by line, adds its liquids, runs the process as scripted, then clears and redraws. It plays in real time here; use the controls to speed it up, pause or scrub. A still from mid-process is kept as the fallback.</p>')
    for oid, sc, title in SS:
        low = oid.lower()
        pn = "".join(panel(f"{oid}-{m[0].upper()}", read(f"{low}-{sc}-{m}.svg", f"{low}{m[0]}"), "anim", f' <span class="muted">{m}</span>') for m in ("dark", "light"))
        parts.append(card(oid, title, pn, "ss"))
        ids.append(oid)
    parts.append("</section>")
    parts.append('<section><h2 id="sec-pb">Progress bars <small>PB-01 to PB-04</small></h2><p class="lead">PB-01 is the standard look; PB-02 to PB-04 are temperOS themed. For boot, loading and saving. PB-01 and PB-03 show the whole job above and the current file below.</p>')
    for oid, k, title in PB:
        low = oid.lower()
        pn = "".join(panel(f"{oid}-{m[0].upper()}", read(f"{low}-{k}-{m}.svg", f"{low}{m[0]}"), "anim", f' <span class="muted">{m}</span>') for m in ("dark", "light"))
        parts.append(card(oid, title, pn, "pb"))
        ids.append(oid)
    parts.append("</section>")
    parts.append('<section><h2 id="sec-ai">Generic application icons <small>AI-01 to AI-12</small></h2><p class="lead">Neutral icons for small programs that have no icon of their own. Shown large and at 48, 32 and 24 px, on dark and on light.</p><div class="icongrid">')
    for oid, n in AI:
        low = oid.lower()
        cells = []
        for m, bg in (("dark", "tile-d"), ("light", "tile-l")):
            svg = read(f"{low}-{n}-{m}.svg", f"{low}{m[0]}")
            small = "".join(f'<span class="sz" style="width:{s}px;height:{s}px">{read(f"{low}-{n}-{m}.svg", f"{low}{m[0]}{s}")}</span>' for s in (48, 32, 24))
            cells.append(f'<div class="tile {bg}"><span class="big">{svg}</span><span class="row">{small}</span><i>{oid}-{m[0].upper()}</i></div>')
        parts.append(f'<article class="opt icon" id="{oid}" data-id="{oid}"><h3><span class="id">{oid}</span> {n.replace("generic-", "").capitalize()}</h3><div class="pair">{"".join(cells)}</div>{notes(oid)}</article>')
        ids.append(oid)
    parts.append("</div></section>")
    parts.append('<section><h2 id="sec-wp">More wallpapers <small>WP-03 to WP-08</small></h2><p class="lead">Six industrial designs from the simplest and blockiest to the most intricate. WP-01 (steel) and WP-02 (strata) were approved earlier. Click a picture to see it large. Shown at 16:9; the other screen shapes are made after approval.</p>')
    for oid, k, title in WP:
        low = oid.lower()
        pn = "".join(panel(f"{oid}-{m[0].upper()}", read(f"{low}-{k}-{m}.svg", f"{low}{m[0]}"), "wall", f' <span class="muted">{m}</span>') for m in ("dark", "light"))
        parts.append(card(oid, title, pn))
        ids.append(oid)
    parts.append("</section>")
    body = "\n".join(parts)
    return PAGE.replace("%%BODY%%", body).replace("%%IDS%%", json.dumps(ids))


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>temperOS artwork review: options</title>
<meta name="claude:search" content="A review page for new artwork options: slow-redraw industrial screen savers, progress bars, generic application icons and wallpapers. Each option has a unique ID, animation controls, a notes box and a keep, change or drop choice, with a button to copy all notes. Dark interface, a gallery or contact sheet.">
<style>
:root{color-scheme:dark;--bg:#14181c;--card:#1c2227;--line:#2c353d;--ink:#e4e8ec;--mute:#8c97a2;--acc:#e2c58c;--blue:#4f7fb5}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
header{position:sticky;top:0;z-index:5;background:#14181cf2;border-bottom:1px solid var(--line);padding:10px 24px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
header b{font-size:16px}nav a{color:var(--mute);text-decoration:none;margin-right:14px}nav a:hover{color:var(--ink)}
button{background:#2a323b;color:var(--ink);border:1px solid #3a444d;border-radius:8px;padding:7px 12px;font:inherit;cursor:pointer}button:hover{background:#34404a}
main{max-width:1280px;margin:0 auto;padding:12px 24px 80px}h2{font-size:24px;margin:44px 0 6px}h2 small{color:var(--mute);font-weight:400;font-size:15px;margin-left:8px}
.lead{color:var(--mute);max-width:820px;margin:0 0 18px}.intro{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 20px;margin-top:18px}
.opt{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:0 0 20px}h3{margin:0 0 12px;font-size:17px}.id{display:inline-block;background:var(--acc);color:#20262c;font-weight:700;border-radius:6px;padding:1px 8px;margin-right:8px;font-size:14px}
.panels{display:grid;grid-template-columns:1fr 1fr;gap:14px}.panel{margin:0}.art{border-radius:10px;overflow:hidden;line-height:0;border:1px solid var(--line)}.art svg{width:100%;height:auto;display:block}
figcaption{font-size:13px;color:var(--ink);padding-top:6px}.muted{color:var(--mute);font-weight:400}.ctl{display:flex;gap:10px;align-items:center;margin:10px 0 2px;flex-wrap:wrap;color:var(--mute);font-size:13px}.ctl input[type=range]{flex:1;min-width:160px}
.notes{margin-top:12px;display:grid;gap:8px}.verdict{display:flex;gap:14px}.verdict label{cursor:pointer;color:var(--mute)}textarea{width:100%;background:#12161a;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:8px;font:inherit;resize:vertical}
.icongrid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.icon .pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}.tile{border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}
.tile-d{background:#20262c}.tile-l{background:#e3e7ea}.tile i{font-style:normal;font-size:12px;color:#8c97a2;font-weight:600}.tile-l i{color:#5d6c77}.big svg{width:96px;height:96px}.row{display:flex;gap:12px;align-items:center}.sz svg{width:100%;height:100%}
.wall{cursor:zoom-in}#lb{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;z-index:20;cursor:zoom-out;padding:20px}#lb.on{display:flex}#lb div{width:min(96vw,1700px)}#lb svg{width:100%;height:auto;display:block;border-radius:10px}
#sum{width:100%;min-height:120px}.bar{display:flex;gap:10px;align-items:center;margin-top:10px;flex-wrap:wrap}.count{color:var(--mute)}
@media(max-width:820px){.panels,.icongrid,.icon .pair{grid-template-columns:1fr}}
</style></head><body>
<header><b>temperOS artwork review</b><nav><a href="#sec-ss">Screen savers</a><a href="#sec-pb">Progress bars</a><a href="#sec-ai">App icons</a><a href="#sec-wp">Wallpapers</a><a href="#summary">My notes</a></nav><span class="count" id="count"></span></header>
<main>
<div class="intro"><b>How to review.</b> Every option has a unique ID (for example <span class="id">SS-02</span>), and each dark or light version adds a letter (SS-02-D, SS-02-L). Mark each option Keep, Change or Drop and write notes in its box. Your notes stay in this browser. At the bottom, <i>My notes</i> gathers them all so you can copy the lot and paste it back to me, or just refer to IDs in your reply.</div>
%%BODY%%
<section id="summary"><h2>My notes</h2><p class="lead">Everything you have marked or written, by ID. Copy it and paste it into the chat.</p>
<textarea id="sum" readonly></textarea><div class="bar"><button id="copy">Copy all notes</button><button id="clear">Clear all notes</button><span class="count" id="cmsg"></span></div></section>
</main>
<div id="lb"><div></div></div>
<script>
(function(){
var IDS=%%IDS%%, store={};
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}
function summarise(){var out=[],n=0;IDS.forEach(function(id){var v=ls('tr-v-'+id)||'',t=ls('tr-n-'+id)||'';if(v||t){n++;out.push(id+(v?' ['+v+']':'')+(t?': '+t.replace(/\s*\n\s*/g,' / '):''));}});
 document.getElementById('sum').value=out.join('\n')||'(nothing marked yet)';document.getElementById('count').textContent=n+' of '+IDS.length+' options marked';}
document.querySelectorAll('textarea[data-id]').forEach(function(t){var id=t.dataset.id;t.value=ls('tr-n-'+id)||'';t.addEventListener('input',function(){ls('tr-n-'+id,t.value);summarise();});});
document.querySelectorAll('.verdict').forEach(function(d){var id=d.dataset.id,cur=ls('tr-v-'+id);d.querySelectorAll('input').forEach(function(r){if(r.value===cur)r.checked=true;r.addEventListener('click',function(){if(ls('tr-v-'+id)===r.value){r.checked=false;ls('tr-v-'+id,'');}else ls('tr-v-'+id,r.value);summarise();});});});
document.getElementById('copy').onclick=function(){var s=document.getElementById('sum');s.select();var m=document.getElementById('cmsg');try{navigator.clipboard.writeText(s.value).then(function(){m.textContent='Copied.';},function(){m.textContent='Select the text above and copy it.';});}catch(e){m.textContent='Select the text above and copy it.';}};
document.getElementById('clear').onclick=function(){if(!confirm2())return;IDS.forEach(function(id){ls('tr-v-'+id,'');ls('tr-n-'+id,'');});document.querySelectorAll('textarea[data-id]').forEach(function(t){t.value='';});document.querySelectorAll('.verdict input').forEach(function(r){r.checked=false;});summarise();};
var armed=false;function confirm2(){var b=document.getElementById('clear');if(!armed){armed=true;b.textContent='Click again to clear everything';setTimeout(function(){armed=false;b.textContent='Clear all notes';},4000);return false;}armed=false;b.textContent='Clear all notes';return true;}
/* animation controls */
document.querySelectorAll('.opt[data-anim]').forEach(function(card){
 var kind=card.dataset.anim;if(!kind)return;var svgs=card.querySelectorAll('.art.anim svg');if(!svgs.length)return;
 var dur=parseFloat(svgs[0].getAttribute('data-dur'))||60,speed=1,playing=true,t=0,last=null;
 var c=document.createElement('div');c.className='ctl';
 var pb=document.createElement('button');pb.textContent='Pause';
 var sb=document.createElement('button');var lab=document.createElement('span');
 var rg=document.createElement('input');rg.type='range';rg.min=0;rg.max=dur;rg.step=0.1;rg.value=0;
 c.appendChild(pb);c.appendChild(sb);c.appendChild(rg);c.appendChild(lab);card.querySelector('.panels').after(c);
 var speeds=[1,2,4];function show(){sb.textContent='Speed '+speed+'x';lab.textContent=Math.floor(t%dur)+' s of '+Math.round(dur)+' s';}
 function set(v){svgs.forEach(function(s){try{s.pauseAnimations();s.setCurrentTime(v);}catch(e){}});}
 pb.onclick=function(){playing=!playing;pb.textContent=playing?'Pause':'Play';};
 sb.onclick=function(){speed=speeds[(speeds.indexOf(speed)+1)%speeds.length];show();};
 rg.oninput=function(){t=parseFloat(rg.value);set(t);show();};
 function frame(now){if(last===null)last=now;var dt=(now-last)/1000;last=now;if(playing){t+=dt*speed;set(t);rg.value=t%dur;show();}requestAnimationFrame(frame);}
 show();requestAnimationFrame(frame);
});
/* lightbox for wallpapers */
var lb=document.getElementById('lb');document.querySelectorAll('.art.wall').forEach(function(a){a.addEventListener('click',function(){lb.firstChild.innerHTML=a.innerHTML;lb.classList.add('on');});});
lb.addEventListener('click',function(){lb.classList.remove('on');lb.firstChild.innerHTML='';});document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.click();});
summarise();
})();
</script></body></html>
"""

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(build(), encoding="utf-8")
    print(OUT / "index.html", (OUT / "index.html").stat().st_size)
