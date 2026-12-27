#!/usr/bin/env python3
"""Grava métricas da execução em ~/.claude/claude-review-metrics.jsonl e imprime um resumo.
Uso: metrics.py <run_dir>
Requer $RUN/start (epoch) criado no início. Complemente depois, à mão, com plano (%) e tokens.
"""
import collections, glob, json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import load_list, load_results

run = pathlib.Path(sys.argv[1])
if (run / "state.json").exists():
    st = json.loads((run / "state.json").read_text())
elif (run / "tasks.json").exists():  # execução sem grafo (--sem-grafo): infere pelo tasks.json, tarefa concluída = saída existe
    tk = json.loads((run / "tasks.json").read_text())
    st = {"tasks": [{"model": t["model"], "status": "done" if pathlib.Path(t["saida"]).exists() else "pending"} for t in tk], "sem_grafo": True}
else:
    st = {"tasks": [], "mode": "rapido"}
cands, res = load_list(run, "cands/*.json"), load_results(run)
funil = collections.defaultdict(lambda: collections.Counter())
for c in cands: funil[c.get("angulo", "?")]["candidatos"] += 1
for r in res: funil[r.get("angulo", "?")][r.get("veredito", "?")] += 1
agentes = collections.Counter(t["model"] for t in st["tasks"] if t["status"] in ("done", "failed"))
start = float((run / "start").read_text()) if (run / "start").exists() else None
filt = run / "diff.filtrado.patch"
rec = {"quando": time.strftime("%Y-%m-%dT%H:%M:%S"), "projeto": st.get("project"), "branch": st.get("branch"),
       "alvo": st.get("target"), "modo": (json.loads((run / "plan.json").read_text()).get("modo") if (run / "plan.json").exists() else ("rapido" if not st["tasks"] else "completo")), "duracao_s": round(time.time() - start) if start else None,
       "agentes_por_modelo": dict(agentes), "funil_por_angulo": {k: dict(v) for k, v in funil.items()},
       "linhas_diff": sum(1 for l in (run / "diff.patch").read_text(errors="replace").splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))),
       "plano_pct": None, "tokens": None, "achados_uteis": None, "falsos_positivos": None}
log = pathlib.Path.home() / ".claude" / "claude-review-metrics.jsonl"
log.parent.mkdir(exist_ok=True)
with log.open("a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"duracao={rec['duracao_s']}s agentes={rec['agentes_por_modelo']}")
for a, v in rec["funil_por_angulo"].items(): print(f"  {a}: {v}")
print("gravado em", log)

