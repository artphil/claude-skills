#!/usr/bin/env python3
"""Renderiza state.json em graph.html: HTML/CSS/JS puro, sem dependências externas.
Colunas = etapas (profundidade nas dependências), cartões = tarefas, setas = dependências.
Recarrega sozinho a cada 2s enquanto houver tarefas pendentes/rodando.
Uso: python3 render_graph.py <run_dir>
"""
import html, json, sys, pathlib

run = pathlib.Path(sys.argv[1])
st = json.loads((run / "state.json").read_text())
tasks = st.get("tasks", [])
byid = {t["id"]: t for t in tasks}

# nível = maior profundidade entre as dependências
level = {}
def lv(i, seen=()):
    if i in level: return level[i]
    deps = [d for d in byid[i].get("deps", []) if d in byid and d not in seen]
    level[i] = 0 if not deps else 1 + max(lv(d, seen + (i,)) for d in deps)
    return level[i]
for t in tasks: lv(t["id"])

cols = {}
for t in tasks: cols.setdefault(level[t["id"]], []).append(t)

cnt = {}
for t in tasks: cnt[t["status"]] = cnt.get(t["status"], 0) + 1
total = len(tasks) or 1
done = cnt.get("done", 0) + cnt.get("failed", 0) + cnt.get("skipped", 0)
running = cnt.get("running", 0)
finished = bool(tasks) and done == total
label = {"pending": "Na fila", "running": "Rodando", "done": "Concluído", "failed": "Falhou", "skipped": "Pulado"}
E = html.escape

col_html = ""
for n in sorted(cols):
    stage = next((t["stage"] for t in cols[n] if t.get("stage")), f"Etapa {n + 1}")
    cards = ""
    for t in cols[n]:
        cards += (
            f'<div class="card {t["status"]}" id="n-{E(t["id"])}" data-deps="{E(",".join(t.get("deps", [])))}">'
            f'<div class="top"><b>{E(t["label"])}</b><span class="badge">{label.get(t["status"], t["status"])}</span></div>'
            f'<div class="meta"><span class="m {E(t["model"])}">{E(t["model"])}</span>'
            f'{" · " + E(t["agent"][:8]) if t.get("agent") else ""}</div>'
            f'{"<div class=note>" + E(t["note"]) + "</div>" if t.get("note") else ""}</div>'
        )
    col_html += f'<section class="col"><h3>{E(stage)}</h3>{cards}</section>'

ctx = " · ".join(x for x in (
    ("Projeto: <b>" + E(st["project"]) + "</b>") if st.get("project") else "",
    ("Branch: <b>" + E(st["branch"]) + "</b>") if st.get("branch") else "",
    ("Alvo: <b>" + E(st["target"]) + "</b>") if st.get("target") else "") if x)
pct = int(100 * done / total)
reload_js = "" if finished else (
    "try{const y=sessionStorage.getItem('cr-y');if(y)scrollTo(0,+y);}catch(e){}\n"
    "addEventListener('scroll',()=>{try{sessionStorage.setItem('cr-y',scrollY)}catch(e){}});\n"
    "setTimeout(()=>location.reload(),2000);")
page = f"""<!doctype html><html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>claude-review {'(concluído)' if finished else '(rodando)'}</title>
<style>
:root{{--bg:#f6f7f9;--fg:#1f2328;--card:#fff;--line:#b8bfc8;--pend:#9aa3ad;--run:#d9a400;--ok:#2e9e5b;--bad:#d64545}}
@media(prefers-color-scheme:dark){{:root{{--bg:#16181c;--fg:#e6e8eb;--card:#22262b;--line:#4a525c}}}}
body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:14px system-ui,sans-serif}}
h2{{margin:0 0 4px}} .ctx{{font-size:13px;margin-bottom:6px}} .sub{{opacity:.75;margin-bottom:10px}}
.bar{{height:10px;background:var(--line);border-radius:6px;overflow:hidden;margin:8px 0 12px}}
.bar i{{display:block;height:100%;width:{pct}%;background:var(--ok);transition:width .4s}}
.legend{{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:14px;font-size:12px}}
.legend span::before{{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;background:var(--c)}}
#wrap{{position:relative;overflow-x:auto}}
#cols{{display:flex;gap:56px;align-items:flex-start;position:relative;z-index:1;min-width:max-content}}
.col{{width:210px}} .col h3{{margin:0 0 8px;font-size:12px;text-transform:uppercase;letter-spacing:.05em;opacity:.7}}
.card{{background:var(--card);border:2px solid var(--pend);border-left-width:6px;border-radius:8px;padding:8px 10px;margin-bottom:8px;font-size:13px}}
.card .top{{display:flex;justify-content:space-between;gap:6px}} .badge{{font-size:11px;opacity:.8;white-space:nowrap}}
.meta{{font-size:11px;opacity:.75;margin-top:3px}} .note{{margin-top:4px;font-size:12px}}
.m{{padding:0 5px;border-radius:4px;background:var(--line);color:var(--fg)}}
.card.running{{border-color:var(--run);animation:p 1.2s infinite}} .card.done{{border-color:var(--ok)}}
.card.failed{{border-color:var(--bad)}} .card.skipped{{opacity:.5;border-style:dashed}}
@keyframes p{{50%{{box-shadow:0 0 0 4px rgba(217,164,0,.3)}}}}
svg{{position:absolute;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}}
path{{fill:none;stroke:var(--line);stroke-width:1.2;opacity:.55}} path.act{{stroke:var(--run);stroke-width:2;opacity:1}}
</style></head><body>
<h2>claude-review: {'concluído' if finished else 'em andamento'}</h2>
<div class="ctx">{ctx}</div>
<div class="sub">{done}/{total} tarefas · {running} rodando agora (limite {st.get('max_parallel','?')} em paralelo){'' if finished else ' · atualiza sozinho a cada 2s'}</div>
<div class="bar"><i></i></div>
<div class="legend">
<span style="--c:var(--pend)">Na fila</span><span style="--c:var(--run)">Rodando</span>
<span style="--c:var(--ok)">Concluído</span><span style="--c:var(--bad)">Falhou</span><span style="--c:#ccc">Pulado</span>
<span>Setas: "só começa depois de"</span></div>
<div id="wrap"><svg id="s"></svg><div id="cols">{col_html}</div></div>
<script>
const wrap=document.getElementById('wrap'),svg=document.getElementById('s');
function draw(){{
  const W=wrap.scrollWidth,H=wrap.scrollHeight,o=wrap.getBoundingClientRect();
  svg.setAttribute('viewBox',`0 0 ${{W}} ${{H}}`);svg.style.width=W+'px';svg.style.height=H+'px';
  let p='';
  document.querySelectorAll('.card').forEach(c=>{{
    (c.dataset.deps||'').split(',').filter(Boolean).forEach(d=>{{
      const a=document.getElementById('n-'+d);if(!a)return;
      const r1=a.getBoundingClientRect(),r2=c.getBoundingClientRect();
      const x1=r1.right-o.left+wrap.scrollLeft,y1=r1.top+r1.height/2-o.top;
      const x2=r2.left-o.left+wrap.scrollLeft,y2=r2.top+r2.height/2-o.top,m=(x1+x2)/2;
      const act=c.classList.contains('running')?' class="act"':'';
      p+=`<path${{act}} d="M${{x1}},${{y1}} C${{m}},${{y1}} ${{m}},${{y2}} ${{x2}},${{y2}}"/>`;
    }});
  }});
  svg.innerHTML=p;
}}
addEventListener('load',draw);addEventListener('resize',draw);
{reload_js}
</script></body></html>"""
(run / "graph.html").write_text(page)
print(run / "graph.html")

