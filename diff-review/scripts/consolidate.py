#!/usr/bin/env python3
"""Consolidação e triagem sem gastar agente.
  consolidate.py <run> merge [prefixo=S] [saida=V]
      Lê cands/<prefixo>*.json, valida, remove duplicados e itens já avaliados em results/,
      DESCARTA candidato cuja `evidencia` literal não existe no arquivo nem no diff (marca `nota_script` se estiver
      fora das linhas citadas ou do hunk), ATRIBUI ids novos (<prefixo>001...), anexa risco (prep.json) e grava batches/<saida><n>.json
      com até 5 candidatos. Imprime resumo (candidatos, duplicados, saturação, lotes).
  consolidate.py <run> report
      Imprime JSON compacto para o relatório final: confirmados (por severidade) e incertos, já deduplicados
      por id (opus > lacunas > validação). O orquestrador escreve o texto a partir dele.
  consolidate.py <run> triage
      Lê results/ (veredito do opus sobrescreve o anterior, por id) e imprime o que precisa de opus.
Candidato: {arquivo, linhas:"12-18", angulo, descricao, evidencia, confianca}  (id do agente é ignorado)
Resultado: candidato + {id, veredito: confirmado|descartado|incerto, severidade, justificativa}
Nomes em results/: V<n>.json (validação), VG<n>.json (lacunas), O<n>.json (opus; sobrescreve por id).
"""
import difflib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import load_list, load_results, norm_path, jaccard, check_evidencia, diff_ranges

run = pathlib.Path(sys.argv[1]); cmd = sys.argv[2]
def rng(c):
    s = str(c.get("linhas", "0")).replace(" ", "").split("-")
    try: return int(s[0]), int(s[-1])
    except ValueError: return 0, 0
SIM_CAUSA = 0.3  # similaridade de palavras (cenario+descricao) acima da qual dois itens do mesmo arquivo são a mesma causa
def same(a, b):
    """Mesmo arquivo E (linhas próximas com descrição parecida, OU descrição muito parecida a qualquer distância).
    Calibrado em dados reais: duplicatas ficam entre 0,33 e 0,50; itens distintos, em 0,16 ou menos."""
    if a["arquivo"] != b["arquivo"]: return False
    ta = str(a.get("descricao", "")) + " " + str(a.get("cenario", ""))
    tb = str(b.get("descricao", "")) + " " + str(b.get("cenario", ""))
    if jaccard(ta, tb) >= SIM_CAUSA: return True
    (a1, a2), (b1, b2) = rng(a), rng(b)
    if a2 < b1 - 2 or b2 < a1 - 2: return False
    return difflib.SequenceMatcher(None, ta.lower(), tb.lower()).ratio() > 0.5

prep = json.loads((run / "prep.json").read_text()) if (run / "prep.json").exists() else {}
risco = {norm_path(k): v for k, v in prep.get("risco", {}).items()}
order = {"alto": 0, "medio": 1, "baixo": 2}

if cmd == "merge":
    prefix = sys.argv[3] if len(sys.argv) > 3 else "S"
    outp = sys.argv[4] if len(sys.argv) > 4 else "V"
    cands = load_list(run, f"cands/{prefix}*.json")
    done = load_results(run)
    uniq, dups, semev, perdidos = [], 0, 0, []
    plan = json.loads((run / "plan.json").read_text()) if (run / "plan.json").exists() else {}
    raiz = plan.get("raiz", ".")
    dfile = next((run / n for n in ("diff.filtrado.patch", "diff.patch") if (run / n).exists()), None)
    dtext = dfile.read_text(errors="replace") if dfile else ""
    ranges = diff_ranges(dtext)
    for c in cands:
        ok, flag = check_evidencia(c, raiz, dtext, ranges)
        if not ok:
            semev += 1; perdidos.append({**{k: c.get(k) for k in ("arquivo", "linhas", "angulo", "descricao", "evidencia")}, "motivo": flag}); continue
        if flag: c["nota_script"] = flag
        if any(same(c, d) for d in done):
            dups += 1; continue
        m = next((u for u in uniq if same(c, u)), None)
        if m:
            m["passes"] += 1; dups += 1
            if c.get("confianca", 0) > m.get("confianca", 0):
                m.update({k: c[k] for k in ("descricao", "evidencia", "confianca") if k in c})
        else:
            c.pop("id", None); c["passes"] = 1; c["risco"] = risco.get(c["arquivo"], "medio"); uniq.append(c)
    uniq.sort(key=lambda c: (order.get(c["risco"], 1), -c.get("confianca", 0)))
    for i, c in enumerate(uniq, 1): c["id"] = f"{prefix}{i:03d}"
    (run / "batches").mkdir(exist_ok=True)
    n = 0
    for i in range(0, len(uniq), 5):
        n += 1; (run / "batches" / f"{outp}{n}.json").write_text(json.dumps(uniq[i:i + 5], ensure_ascii=False, indent=1))
    multi = sum(1 for c in uniq if c["passes"] > 1)
    (run / "batches" / f"sem_evidencia_{prefix}.json").write_text(json.dumps(perdidos, ensure_ascii=False, indent=1))  # auditável: o que o script descartou
    print(f"sem_evidencia={semev} candidatos={len(cands)} unicos={len(uniq)} duplicados={dups} em_mais_de_um_passe={multi} lotes_validacao={n} ({outp}1..{outp}{n})")
elif cmd == "triage":
    res = load_results(run)
    inc = [r["id"] for r in res if r.get("veredito") == "incerto" and "id" in r]
    alto = [r["id"] for r in res if r.get("veredito") == "confirmado" and r.get("severidade") == "alta" and "id" in r]
    com = {c["arquivo"] for c in load_list(run, "cands/*.json")}
    sem = [f for f, r in risco.items() if r == "alto" and f not in com]
    cont = {k: sum(1 for r in res if r.get("veredito") == k) for k in ("confirmado", "descartado", "incerto")}
    print(json.dumps({"contagem": cont, "opus_incertos": inc, "opus_altos": alto, "opus_arquivos_alto_sem_candidato": sem}, ensure_ascii=False))
elif cmd == "report":
    res = load_results(run)
    ordem = {"alta": 0, "media": 1, "baixa": 2}
    keep = ("id", "arquivo", "linhas", "angulo", "severidade", "titulo", "justificativa", "correcao")
    conf = sorted((r for r in res if r.get("veredito") == "confirmado"), key=lambda r: (ordem.get(r.get("severidade"), 3), r["arquivo"]))
    inc = [r for r in res if r.get("veredito") == "incerto"]
    out = {"confirmados": [{k: r.get(k) for k in keep} for r in conf],
           "incertos": [{k: r.get(k) for k in keep} for r in inc],
           "descartados": sum(1 for r in res if r.get("veredito") == "descartado")}
    print(json.dumps(out, ensure_ascii=False))

