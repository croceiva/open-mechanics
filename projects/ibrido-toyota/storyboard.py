"""Impagina copione.yaml come pagina HTML dello storyboard (voce, inquadrature, note per sequenza).

    python3 projects/ibrido-toyota/storyboard.py   -> build/ibrido-toyota/storyboard/index.html
Le immagini e i video delle sequenze vanno in build/ibrido-toyota/storyboard/img/.
"""
import html
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "ibrido-toyota" / "storyboard"
OUT.mkdir(parents=True, exist_ok=True)
e = html.escape
C = yaml.safe_load((HERE / "copione.yaml").read_text())
SEQ = [dict(ch=q["capitolo"], t=q["titolo"], voice=q["voce"], note=q.get("note") or "",
            media=[("v", m) if m.endswith(".mp4") else ("i", m) for m in q["media"]],
            beats=[(b["vista"], b["azione"], b["etichetta"]) for b in q["inquadrature"]]) for q in C["sequenze"]]
TODO = C["da_fare"]
WPS=2.35
t=0
for s in SEQ: s["start"]=t; s["dur"]=len(s["voice"].split())/WPS+3; t+=s["dur"]
TOT=t; words=sum(len(s["voice"].split()) for s in SEQ)
fm=lambda x: f"{int(x//60)}:{int(x%60):02d}"
def media(m):
    k,f=m
    if k=="v": return f'<video src="img/{f}" controls muted loop playsinline preload="metadata"></video>'
    return f'<img src="img/{f}.jpg" alt="" loading="lazy">'
cards="";chp=None
for i,s in enumerate(SEQ):
    if s["ch"]!=chp:
        chp=s["ch"]; cards+=f'<div class="chap">{e(chp)}</div>'
    bt="".join(f'<tr><td class="tag">{e(a)}</td><td>{e(b)}</td><td class="lab">{e(c) if c else "—"}</td></tr>' for a,b,c in s["beats"])
    cards+=f'''<section class="seq" id="s{i+1}">
<header><span class="n">{i+1:02d}</span><h2>{e(s["t"])}</h2><span class="tm">{fm(s["start"])} – {fm(s["start"]+s["dur"])}</span></header>
<div class="media m{min(len(s["media"]),3)}">{"".join(media(m) for m in s["media"])}</div>
<h3>Voce</h3><p class="voice">{e(s["voice"])}</p>
<h3>Cosa si vede</h3><div class="tw"><table><thead><tr><th>Vista</th><th>Azione</th><th>Etichetta a schermo</th></tr></thead><tbody>{bt}</tbody></table></div>
{f'<p class="note">{e(s["note"])}</p>' if s["note"] else ""}</section>'''
nav="".join(f'<a href="#s{i+1}"><b>{i+1:02d}</b>{e(s["t"])}</a>' for i,s in enumerate(SEQ))
page=f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(C["titolo"])}: copione e storyboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
:root{{--bg:#050C18;--ink:#E6F2FF;--mute:#8FA5BE;--ac:#4FC3FF;--line:rgba(92,180,255,.18)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Space Grotesk",system-ui,sans-serif}}
.wrap{{max-width:1120px;margin:0 auto;padding:40px 20px 80px}}
h1{{font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 10px;font-weight:600}}
.lead{{color:var(--mute);max-width:780px;margin:0 0 18px}}.lead a{{color:var(--ac)}}
.facts{{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 28px;padding:0;list-style:none}}
.facts li{{border:1px solid var(--line);border-radius:8px;padding:8px 12px;font:14px "JetBrains Mono",monospace;color:var(--mute)}}.facts b{{color:var(--ink);font-weight:400}}
.todo{{border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:0 0 30px}}.todo h2{{margin:0 0 8px;font-size:18px}}.todo ul{{margin:0;padding-left:18px;color:var(--mute)}}
nav{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:6px;margin:0 0 30px}}
nav a{{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:8px 10px;font-size:14px}}nav a:hover{{border-color:var(--ac)}}nav b{{font:400 12px "JetBrains Mono",monospace;color:var(--ac);margin-right:8px}}
.chap{{font:400 13px "JetBrains Mono",monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--ac);margin:46px 0 0;padding-top:16px;border-top:2px solid var(--ac)}}
.seq{{border-top:1px solid var(--line);padding:30px 0}}.chap+.seq{{border-top:none;padding-top:14px}}
.seq header{{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin-bottom:14px}}
.seq .n{{font:400 14px "JetBrains Mono",monospace;color:var(--ac)}}.seq h2{{margin:0;font-size:24px;font-weight:600;flex:1}}.seq .tm{{font:400 14px "JetBrains Mono",monospace;color:var(--mute)}}
.media{{display:grid;gap:10px;margin-bottom:18px}}.media.m2{{grid-template-columns:1fr 1fr}}.media.m3{{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}}
.media img,.media video{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px;border:1px solid var(--line);display:block;background:#000}}
h3{{font:400 12px "JetBrains Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--ac);margin:0 0 8px}}
.voice{{font-size:18px;line-height:1.7;border-left:2px solid var(--ac);padding-left:16px;margin:0 0 22px;max-width:860px}}
.tw{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:15px;margin-bottom:12px}}th{{text-align:left;font:400 12px "JetBrains Mono",monospace;color:var(--mute);padding:6px 10px;border-bottom:1px solid var(--line)}}
td{{padding:8px 10px;border-bottom:1px solid rgba(92,180,255,.08);vertical-align:top}}td.tag{{font:400 13px "JetBrains Mono",monospace;color:var(--ac);white-space:nowrap}}td.lab{{color:var(--mute);font-size:14px}}
.note{{font-size:14px;color:var(--mute);margin:6px 0 0}}
@media (max-width:760px){{.media.m2{{grid-template-columns:1fr}}.voice{{font-size:17px}}}}
</style></head><body><div class="wrap">
<h1>{e(C["titolo"])}</h1>
<p class="lead">Copione completo, seconda bozza. Per ogni sequenza: il testo della voce, cosa si vede inquadratura per inquadratura e le etichette a schermo. Le immagini sono prove; la sequenza 06 è già montata come esempio. Calcoli e fonti: <code>metodo.md</code> e <code>data/</code> nel repository.</p>
<ul class="facts"><li>voce stimata <b>{fm(TOT)}</b></li><li>parole <b>{words}</b></li><li>sequenze <b>{len(SEQ)}</b></li><li>numeri <b>Prius 3ª generazione</b></li><li>lingua <b>italiano · inglese dopo</b></li></ul>
<div class="todo"><h2>Visual ancora da fare</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in TODO)}</ul></div>
<nav>{nav}</nav>
{cards}
</div></body></html>'''
(OUT / "index.html").write_text(page)
print(fm(TOT),words,len(SEQ))
