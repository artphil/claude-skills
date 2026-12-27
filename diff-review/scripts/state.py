#!/usr/bin/env python3
"""Atualiza state.json e regenera o grafo em UMA chamada.
Uso: state.py <run_dir> '<json>'
<json> = objeto ou lista de objetos; cada um tem "id" e os campos a definir.
Id novo cria a tarefa (precisa de label, model, stage; deps opcional).
Campos de meta no topo: {"meta": {"project":..,"branch":..,"target":..,"max_parallel":6}}
Exemplo: state.py $RUN '[{"id":"P0","status":"done","note":"5 lotes"},{"id":"S1","label":"bugs L1","model":"haiku","stage":"Varredura","deps":["P0"],"status":"running","agent":"a1b2"}]'
"""
import json, pathlib, subprocess, sys

run = pathlib.Path(sys.argv[1])
f = run / "state.json"
st = json.loads(f.read_text()) if f.exists() else {"max_parallel": 6, "tasks": []}
patch = json.loads(sys.argv[2])
for p in (patch if isinstance(patch, list) else [patch]):
    if "meta" in p:
        st.update(p["meta"]); continue
    t = next((x for x in st["tasks"] if x["id"] == p["id"]), None)
    if t is None:
        t = {"label": p["id"], "model": "haiku", "stage": "", "deps": [], "status": "pending", "agent": "", "note": ""}
        st["tasks"].append(t)
    t.update(p)
f.write_text(json.dumps(st, ensure_ascii=False, indent=1))
subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "render_graph.py"), str(run)], check=True, stdout=subprocess.DEVNULL)
print("ok", len(st["tasks"]), "tarefas")

