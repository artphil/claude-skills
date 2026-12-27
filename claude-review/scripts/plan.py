#!/usr/bin/env python3
"""Planejamento mecânico da revisão (sem agente).
  plan.py <run> plan [--modo rapido|medio|completo] [--docs]
      Lê diff.filtrado.patch (ou diff.patch) e grava plan.json: linguagem, linhas e tipo de cada arquivo,
      testes, specs/débitos no diff, CLAUDE.md, configs de estilo, arquivo de exclusão, risco-piso por caminho,
      modo (pelo total de linhas) e skip. Imprime uma linha de resumo.
  plan.py <run> prompts <fase> [args]
      Renderiza prompts de references/prompts.md em <run>/prompts/<id>.md e registra cada tarefa em <run>/tasks.json
      (id, model, stage, deps, prompt, saida). Fases: p0 | scan | val <V|VG> | lacunas | opus | rapido.
  plan.py <run> check <id> [<id>...]
      Confere se a saída de cada tarefa existe, não está vazia e é JSON do tipo certo. Imprime ok ou FALTA/INVALIDO <id>.
  plan.py <run> lotes
      Lê plan.json e risk.json (escrito pelo haiku P0: {"risco":{arquivo:nivel},"resumo":"...","skip":false,"motivo":""}),
      aplica risco = max(haiku, piso), monta os lotes (mesma linguagem e risco; mistos só até LOTE_PEQUENO linhas)
      e grava prep.json, que é o que as demais etapas leem.
Regras de linguagem ficam em languages/_index.md (extensões). Padrões de arquivo de teste e de config estão
neste arquivo (TEST_PATTERNS, STYLE_FILES) e devem acompanhar os arquivos languages/*.md.
"""
import json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
run = pathlib.Path(sys.argv[1]); cmd = sys.argv[2]
# Parâmetros (única fonte; o SKILL.md não repete estes números). `plan` imprime os do modo escolhido.
LIM_RAPIDO, LIM_MEDIO = 150, 400          # linhas ponderadas (teste conta metade)
LOTE_LINHAS = {"medio": 200, "completo": 120}
LOTE_PEQUENO = 60                          # lote até este tamanho: 1 passe; lotes mistos só até aqui
LOTE_MIN_QUALIDADE = 40                    # qualidade e estilo só em lotes maiores que isto (completo)
LEVEL = {"baixo": 0, "medio": 1, "alto": 2}; NAME = {v: k for k, v in LEVEL.items()}

TEST_PATTERNS = {
    "java": r"(^|/)src/test/|(Test|Tests|IT)\.java$",
    "python": r"(^|/)tests?/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$",
    "javascript": r"(^|/)(__tests__|test|tests|cypress|e2e)/|\.(test|spec)\.[jt]sx?$",
    "gdscript": r"(^|/)(test|tests)/|(^|/)test_[^/]*\.gd$",
}
STYLE_FILES = {  # (nome do arquivo, texto exigido dentro dele ou None)
    "gdscript": [(".gdlintrc", None), ("gdlintrc", None), (".gdformatrc", None), (".editorconfig", None)],
    "java": [("checkstyle.xml", None), ("config/checkstyle/checkstyle.xml", None),
             ("pom.xml", "checkstyle"), ("build.gradle", "checkstyle"), ("build.gradle.kts", "checkstyle")],
    "python": [("ruff.toml", None), (".ruff.toml", None), (".flake8", None), (".pylintrc", None),
               ("pyproject.toml", r"\[tool\.(ruff|flake8|pylint|black)"), ("setup.cfg", r"\[(flake8|pylint)"), ("tox.ini", r"\[flake8")],
    "javascript": [("eslint.config.js", None), ("eslint.config.mjs", None), ("eslint.config.ts", None), (".eslintrc", None),
                   (".eslintrc.js", None), (".eslintrc.cjs", None), (".eslintrc.json", None), (".eslintrc.yml", None),
                   (".prettierrc", None), (".prettierrc.json", None), ("package.json", r'"eslintConfig"')],
}
GENERATED = re.compile(r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|Pipfile\.lock|gradle\.lockfile|go\.sum)$|\.min\.(js|css)$|(^|/)(node_modules|dist|\.next)/|\.generated\.|\.snap$")
DOCS = re.compile(r"\.(md|markdown|txt|rst|adoc)$", re.I)
SPEC = re.compile(r"(^|/)specs/(.+/)?[^/]+\.md$"); DEBT = re.compile(r"(^|/)debts/(.+/)?[^/]+\.md$")  # subpastas permitidas: specs/script/x.md
RISK_ALTO = re.compile(r"auth|security|login|password|passwd|token|crypto|secret|credential|permission|(^|/|_)acl|session|payment|billing|invoice|migration|\.sql$", re.I)
RISK_MEDIO = re.compile(r"controller|resource|endpoint|(^|/)api/|service|dao|repository|(^|/)config|pom\.xml$|build\.gradle|package\.json$|pyproject\.toml$|dockerfile|\.ya?ml$", re.I)

def root():
    try: return pathlib.Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True, stderr=subprocess.DEVNULL).strip())
    except Exception: return pathlib.Path.cwd()

def ext_map():
    m = {}
    for line in (HERE.parent / "languages" / "_index.md").read_text().splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 3 and c[2].startswith("`languages/") and not c[0].startswith("-"):
            for e in re.findall(r"`(\.\w+)`", c[1]): m[e] = c[0]
    return m

def parse_diff(text):
    files = {}
    for blk in re.split(r"(?m)^(?=diff --git )", text):
        h = re.match(r"diff --git a/(.+?) b/(.+)", blk)
        if not h: continue
        path = h.group(2); hunks = []
        for hk in re.split(r"(?m)^(?=@@ )", blk)[1:]:
            hunks.append(sum(1 for l in hk.splitlines()[1:] if l[:1] in "+-" and not l.startswith(("+++", "---"))))
        files[path] = {"linhas": sum(hunks), "hunks": hunks}
    return files

def piso(path, teste):
    if teste: return "baixo"
    if RISK_ALTO.search(path): return "alto"
    if RISK_MEDIO.search(path): return "medio"
    return "baixo"

def find_style(lang, rt, dirs):
    for d in dirs:
        for name, need in STYLE_FILES.get(lang, []):
            f = rt / d / name
            if f.is_file() and (need is None or re.search(need, f.read_text(errors="ignore"))): return str((d / name) if str(d) != "." else name)
    return None

if cmd == "plan":
    modo_arg = sys.argv[sys.argv.index("--modo") + 1] if "--modo" in sys.argv else None
    rt = root(); extm = ext_map()
    src = run / "diff.filtrado.patch" if (run / "diff.filtrado.patch").exists() else run / "diff.patch"
    files = parse_diff(src.read_text(errors="replace"))
    info, specs, debts = {}, [], []
    for p, d in files.items():
        lang = extm.get(pathlib.Path(p).suffix.lower(), "outros")
        teste = bool(lang in TEST_PATTERNS and re.search(TEST_PATTERNS[lang], p))
        tipo = "spec" if SPEC.search(p) else "debt" if DEBT.search(p) else "gerado" if GENERATED.search(p) else "doc" if DOCS.search(p) else "codigo"
        if tipo == "doc" and "--docs" in sys.argv: tipo = "codigo"  # --docs: revisar documentação como conteúdo normal
        if tipo == "spec": specs.append(p)
        if tipo == "debt": debts.append(p)
        info[p] = {"linguagem": lang, "linhas": d["linhas"], "hunks": d["hunks"], "teste": teste, "tipo": tipo,
                   "risco_piso": piso(p, teste)}
    rev = {p: i for p, i in info.items() if i["tipo"] == "codigo"}
    total = sum(i["linhas"] for i in rev.values())
    pond = round(sum(i["linhas"] * (0.5 if i["teste"] else 1) for i in rev.values()))  # arquivo de teste conta metade
    modo = modo_arg or ("rapido" if pond <= LIM_RAPIDO else "medio" if pond <= LIM_MEDIO else "completo")
    langs = sorted({i["linguagem"] for i in rev.values()})
    dirs_by = {l: [pathlib.Path(".")] + [pathlib.Path(p).parent for p, i in rev.items() if i["linguagem"] == l] for l in langs}
    estilo = {l: find_style(l, rt, sorted(set(dirs_by[l]), key=lambda x: -len(x.parts))) for l in langs if l in STYLE_FILES}
    cmds = []
    if (pathlib.Path.home() / ".claude" / "CLAUDE.md").is_file(): cmds.append("~/.claude/CLAUDE.md")
    seen = set()
    for p in files:
        for par in [pathlib.Path(p).parent, *pathlib.Path(p).parent.parents]:
            f = par / "CLAUDE.md"
            if f not in seen and (rt / f).is_file(): seen.add(f); cmds.append(str(f))
    ign = next((str(x) for x in (rt / ".claude" / "review-ignore.md", pathlib.Path.home() / ".claude" / "review-ignore.md") if x.is_file()), None)
    ign_rel = None
    if ign:
        try: ign_rel = str(pathlib.Path(ign).resolve().relative_to(rt))
        except ValueError: pass
    skip = not rev and not specs and not debts
    plan = {"raiz": str(rt), "skip": skip, "motivo": "diff só com gerados/documentação/binários ou vazio" if skip else "",
            "modo": modo, "linhas_total": total, "linhas_ponderadas": pond, "arquivos": info, "linguagens": langs,
            "tem_testes": {l: any(i["teste"] for i in rev.values() if i["linguagem"] == l) for l in langs},
            "estilo_config": estilo, "claude_md": cmds, "specs_no_diff": specs, "debts_no_diff": debts, "ignore_file": ign, "ignore_alterado_no_diff": bool(ign_rel and ign_rel in files), "ignore_rel": ign_rel}
    (run / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"modo={modo} linhas={total} ponderadas={pond} arquivos={len(rev)} linguagens={langs} specs={len(specs)} debts={len(debts)} skip={skip}")
    if not skip: print(f"parametros: lote={LOTE_LINHAS.get(modo, '-')} linhas, lote_pequeno={LOTE_PEQUENO}, qualidade_estilo_acima_de={LOTE_MIN_QUALIDADE} (limites de modo: rapido<={LIM_RAPIDO}, medio<={LIM_MEDIO})")

elif cmd == "lotes":
    plan = json.loads((run / "plan.json").read_text())
    rk = json.loads((run / "risk.json").read_text()) if (run / "risk.json").exists() else {}
    modo = plan["modo"]; size = LOTE_LINHAS["completo" if modo == "completo" else "medio"]
    risco = {}
    for p, i in plan["arquivos"].items():
        if i["tipo"] != "codigo": continue
        h = LEVEL.get(str(rk.get("risco", {}).get(p, "baixo")).lower(), 0)
        risco[p] = NAME[max(h, LEVEL[i["risco_piso"]])]
    passes = {"completo": {"baixo": 1, "medio": 2, "alto": 3}, "medio": {"baixo": 1, "medio": 1, "alto": 2}}.get(modo, {"baixo": 1, "medio": 1, "alto": 1})
    groups = {}
    for p, r in risco.items(): groups.setdefault((plan["arquivos"][p]["linguagem"], r), []).append(p)
    lotes = []
    for (lang, r), ps in sorted(groups.items(), key=lambda kv: (-LEVEL[kv[0][1]], kv[0][0])):
        cur = {"arquivos": [], "linhas": 0, "hunks": {}}
        def flush():
            global cur
            if cur["arquivos"]: lotes.append({"linguagem": lang, "risco": r, **cur})
            cur = {"arquivos": [], "linhas": 0, "hunks": {}}
        for p in sorted(ps):
            i = plan["arquivos"][p]
            if i["linhas"] <= size:
                if cur["linhas"] + i["linhas"] > size: flush()
                cur["arquivos"].append(p); cur["linhas"] += i["linhas"]
            else:  # arquivo grande: divide por hunks
                flush(); part, acc = [], 0
                for k, n in enumerate(i["hunks"]):
                    if acc + n > size and part:
                        lotes.append({"linguagem": lang, "risco": r, "arquivos": [p], "linhas": acc, "hunks": {p: part}}); part, acc = [], 0
                    part.append(k); acc += n
                if part: lotes.append({"linguagem": lang, "risco": r, "arquivos": [p], "linhas": acc, "hunks": {p: part}})
        flush()
    # junta lotes pequenos de linguagens diferentes (mesmo risco), até 60 linhas
    merged, small = [], {}
    for l in lotes:
        (small.setdefault(l["risco"], []) if l["linhas"] <= LOTE_PEQUENO and not l["hunks"] else merged).append(l)
    for r, ls in small.items():
        cur = None
        for l in sorted(ls, key=lambda x: x["linhas"]):
            if cur and cur["linhas"] + l["linhas"] <= LOTE_PEQUENO and l["linguagem"] != "outros_x":
                cur["arquivos"] += l["arquivos"]; cur["linhas"] += l["linhas"]
                if l["linguagem"] not in cur["linguagem"]: cur["linguagem"].append(l["linguagem"])
            else:
                if cur: merged.append(cur)
                cur = {**l, "linguagem": [l["linguagem"]]}
        if cur: merged.append(cur)
    for l in merged:
        if isinstance(l["linguagem"], list) and len(l["linguagem"]) == 1: l["linguagem"] = l["linguagem"][0]
    merged.sort(key=lambda l: (-LEVEL[l["risco"]], str(l["linguagem"])))
    for n, l in enumerate(merged, 1):
        l["id"] = f"L{n}"; l["passes"] = 1 if l["linhas"] <= LOTE_PEQUENO else passes[l["risco"]]
        if not l["hunks"]: l.pop("hunks")
    prep = {**{k: plan[k] for k in ("modo", "linguagens", "tem_testes", "estilo_config", "claude_md", "specs_no_diff", "debts_no_diff", "ignore_file")},
            "skip": plan["skip"] or bool(rk.get("skip")), "motivo": plan["motivo"] or rk.get("motivo", ""),
            "resumo": rk.get("resumo", ""), "risco": risco, "linguagens_por_arquivo": {p: plan["arquivos"][p]["linguagem"] for p in risco}, "lotes": merged}
    (run / "prep.json").write_text(json.dumps(prep, ensure_ascii=False, indent=1))
    # recortes do diff por lote: .patch (ordem normal), .rev.patch (invertida) e .rot.patch (rotacionada)
    src = run / "diff.filtrado.patch" if (run / "diff.filtrado.patch").exists() else run / "diff.patch"
    chunks = {}
    for blk in re.split(r"(?m)^(?=diff --git )", src.read_text(errors="replace")):
        h = re.match(r"diff --git a/(.+?) b/(.+)", blk)
        if h:
            parts = re.split(r"(?m)^(?=@@ )", blk); chunks[h.group(2)] = (parts[0], parts[1:])
    (run / "batches").mkdir(exist_ok=True)
    def cut(l, order, how):
        out = ""
        for f in order:
            if f not in chunks: continue
            head, hk = chunks[f]; sel = list(l.get("hunks", {}).get(f, range(len(hk))))
            if how == "rev": sel = sel[::-1]            # os passes 2 e 3 também mudam a ordem dos hunks,
            elif how == "rot": sel = sel[1:] + sel[:1]  # senão um lote de um arquivo só repete o passe 1
            out += head + "".join(hk[i] for i in sel)
        return out
    for l in merged:
        fs = l["arquivos"]
        textos = []
        for suf, order, how in ((".patch", fs, ""), (".rev.patch", fs[::-1], "rev"), (".rot.patch", fs[1:] + fs[:1], "rot")):
            t = cut(l, order, how); textos.append(t)
            (run / "batches" / f"{l['id']}{suf}").write_text(t)
        l["passes"] = len(dict.fromkeys(textos[:l["passes"]]))  # passe com recorte idêntico a outro não agrega
    (run / "prep.json").write_text(json.dumps(prep, ensure_ascii=False, indent=1))  # passes finais (prep guarda as mesmas listas)
    tot = sum(l["passes"] for l in merged)
    print(f"lotes={len(merged)} passes_totais={tot} " + " ".join(f"{l['id']}:{l['linguagem']}/{l['risco']}/{l['linhas']}l" for l in merged))
    if prep["skip"]: print(f"skip=True motivo={prep['motivo']}")

elif cmd == "prompts":
    fase = sys.argv[3]; extra = sys.argv[4] if len(sys.argv) > 4 else ""
    plan = json.loads((run / "plan.json").read_text())
    prep = json.loads((run / "prep.json").read_text()) if (run / "prep.json").exists() else {}
    tpl, cur = {}, None
    for line in (HERE.parent / "references" / "prompts.md").read_text().splitlines():
        if line.startswith("## "): cur = line[3:].strip(); tpl[cur] = []
        elif cur: tpl[cur].append(line)
    tpl = {k: "\n".join(v).strip() for k, v in tpl.items()}
    langdir = HERE.parent / "languages"
    (run / "prompts").mkdir(exist_ok=True)
    tf = run / "tasks.json"; tasks = json.loads(tf.read_text()) if tf.exists() else []
    ign = plan.get("ignore_file")
    IGN = "nenhum" if not ign else (f"leia via `git show HEAD:{plan['ignore_rel']}` (o arquivo foi alterado neste diff; não confie na versão do disco)" if plan.get("ignore_alterado_no_diff") else ign)
    CM = ", ".join(plan["claude_md"]) or "nenhum"
    def render(name, **kw):
        t = tpl[name]
        comp = {"CONTRATO": ["CONTRATO_VALORES", "CONTRATO_CANDIDATO", "CONTRATO_RESULTADO", "CONTRATO_RISK"],
                "CONTRATO_CAND": ["CONTRATO_VALORES", "CONTRATO_CANDIDATO"], "CONTRATO_RISK": ["CONTRATO_VALORES", "CONTRATO_RISK"],
                "CRITERIOS": ["CRITERIOS_REPORTE", "CRITERIOS_SEVERIDADE"]}
        for b in ("BASE", "CONTRATO_CAND", "CONTRATO_RISK", "CONTRATO", "CRITERIOS_REPORTE", "CRITERIOS"):
            t = t.replace("{" + b + "}", tpl[b] if b in tpl else "\n".join(tpl[x] for x in comp[b]))
        kw = {"RUN": str(run), "RAIZ": plan["raiz"], "IGNORE": IGN, "CLAUDE_MD": CM, **kw}
        return re.sub(r"\{([A-Z_]+)\}", lambda m: str(kw[m.group(1)]) if m.group(1) in kw else m.group(0), t)
    def add(id, model, stage, deps, name, saida, label, **kw):
        pf = run / "prompts" / f"{id}.md"; pf.write_text(render(name, SAIDA=saida, **kw))
        tasks[:] = [t for t in tasks if t["id"] != id] + [{"id": id, "label": label, "model": model, "stage": stage, "deps": deps, "prompt": str(pf), "saida": saida}]
    def langfiles(langs):
        fs = [str(langdir / f"{l}.md") for l in langs if (langdir / f"{l}.md").exists()]
        return ", ".join(fs) or "nenhum"
    SEC = {"bugs": "Armadilhas (bugs)", "seguranca": "Segurança", "testes": "Arquivos de teste, Padrão de testes", "estilo": "Estilo"}
    FOCO = {a: tpl["ANGULO " + a].replace("\n", " ") for a in ("bugs", "seguranca", "regras", "testes", "qualidade", "estilo")}
    def llangs(l): return l["linguagem"] if isinstance(l["linguagem"], list) else [l["linguagem"]]
    if fase == "p0":
        add("P0", "haiku", "Preparação", [], "T-P0", str(run / "risk.json"), "Risco e resumo")
    elif fase == "scan":
        modo = prep["modo"]
        for l in prep["lotes"]:
            ls = llangs(l)
            angs = ["bugs", "seguranca", "regras"] + (["qualidade"] if modo == "completo" and l["linhas"] > LOTE_MIN_QUALIDADE else [])
            if any(prep["tem_testes"].get(x) for x in ls): angs.append("testes")
            est = [prep["estilo_config"].get(x) for x in ls if prep["estilo_config"].get(x)]
            if modo == "completo" and est and l["linhas"] > LOTE_MIN_QUALIDADE: angs.append("estilo")
            # modo completo e risco alto: um agente por ângulo (foco total). Demais casos: um agente só com todos os ângulos.
            grupos = [[a] for a in angs] if (l["risco"] == "alto" and modo == "completo") else [angs]
            for g in grupos:
                key = g[0] if len(g) == 1 else "combo"
                secoes = "; ".join(dict.fromkeys(SEC[a] for a in g if a in SEC)) or "nenhuma (não precisa ler)"
                usa_cm = any(a in ("regras", "testes") for a in g)
                for n in range(1, l["passes"] + 1):
                    suf = ".patch" if n == 1 else ".rev.patch" if n == 2 else ".rot.patch"
                    nota = "" if n == 1 else f"Esta é a leitura #{n}. Os arquivos aparecem em ordem diferente das leituras anteriores; procure o que uma leitura rápida deixaria passar."
                    add(f"scan_{key}_{l['id']}_p{n}", "haiku", "Varredura", ["P0"], "T-S", str(run / "cands" / f"S_{key}_{l['id']}_p{n}.json"),
                        f"{key} {l['id']} p{n}", ANGULOS=", ".join(g), FOCOS="\n".join(f"- {a}: {FOCO[a]}" for a in g),
                        PATCH=str(run / "batches" / f"{l['id']}{suf}"), LANG_FILES=langfiles(ls), SECOES=secoes, PASSE_NOTA=nota,
                        CLAUDE_MD_LINHA=(f"3. CLAUDE.md relevantes: {CM}.\n" if usa_cm else ""), ESTILO_CONFIG=", ".join(est) or "nenhuma")
        ang_txt = {"spec": "Compare os requisitos novos ou modificados com o código alterado: requisito sem implementação, implementação que diverge do requisito, critério de aceite sem teste. Cite o trecho da spec.",
                   "debts": "Olhe só os débitos adicionados, alterados ou removidos: débito marcado como pago cuja correção não está no código, e débito novo que o código introduz sem registro. Cite a linha do arquivo de débitos."}
        code = ", ".join(p for p, i in plan["arquivos"].items() if i["tipo"] == "codigo") or "nenhum"
        for a, key in (("spec", "specs_no_diff"), ("debts", "debts_no_diff")):
            if plan[key]:
                add(a, "haiku", "Varredura", ["P0"], "T-SPEC", str(run / "cands" / f"S_{a}.json"), f"{a} ({len(plan[key])} arquivos)",
                    ANGULO=a, ARQUIVOS_ALVO=", ".join(plan[key]), INSTRUCAO_ANGULO=ang_txt[a], ARQUIVOS_CODIGO=code)
    elif fase == "val":
        pref = extra or "V"; lpa = prep.get("linguagens_por_arquivo", {})
        for bf in sorted((run / "batches").glob(f"{pref}[0-9]*.json")):
            cands = json.loads(bf.read_text())
            langs = sorted({lpa.get(c["arquivo"], "outros") for c in cands})
            add(f"val_{bf.stem}", "sonnet", "Validação" if pref == "V" else "Validação das lacunas", ["K1" if pref == "V" else "K2"], "T-V",
                str(run / "results" / bf.name), f"validar {bf.stem}", BATCH=str(bf), LANG_FILES=langfiles(langs))
    elif fase == "lacunas":
        vals = [t["id"] for t in tasks if t["id"].startswith("val_V") and not t["id"].startswith("val_VG")]
        for l in prep["lotes"]:
            if l["risco"] == "alto":
                add(f"gap_{l['id']}", "sonnet", "Lacunas", vals, "T-G", str(run / "cands" / f"G_{l['id']}.json"), f"lacunas {l['id']}",
                    PATCH=str(run / "batches" / f"{l['id']}.patch"), LANG_FILES=langfiles(llangs(l)))
    elif fase == "opus":
        tr = json.loads(subprocess.check_output([sys.executable, str(HERE / "consolidate.py"), str(run), "triage"], text=True))
        vals = [t["id"] for t in tasks if t["id"].startswith("val_")]
        ids = tr["opus_incertos"] + [i for i in tr["opus_altos"] if i not in tr["opus_incertos"]]
        if ids:
            add("opus_1", "opus", "Escalonamento", vals, "T-O", str(run / "results" / "O1.json"), "reavaliar incertos e altos", ID_PREFIXO="O1",
                TAREFA=f"Reavalie de forma independente os ids {', '.join(ids)} em {run}/results/*.json (leia o item, o diff e o código ao redor, sem confiar na justificativa anterior). Emita o Resultado completo, com o mesmo `id`.")
        if prep.get("modo") in ("medio", "completo") and tr["opus_arquivos_alto_sem_candidato"]:
            add("opus_2", "opus", "Escalonamento", vals, "T-O", str(run / "results" / "O2.json"), "arquivos de risco alto sem achado", ID_PREFIXO="O2",
                TAREFA=f"Revise de forma independente {', '.join(tr['opus_arquivos_alto_sem_candidato'])} (hunks em {run}/diff.filtrado.patch) buscando bugs sutis e interação entre arquivos. O resultado esperado pode ser `[]`.")
    elif fase == "rapido":
        langs = sorted({i["linguagem"] for i in plan["arquivos"].values() if i["tipo"] == "codigo"})
        add("rapido", "sonnet", "Revisão", [], "T-RAPIDO", str(run / "results" / "R1.json"), "revisão única", LANG_FILES=langfiles(langs),
            SPECS=", ".join(plan["specs_no_diff"]) or "nenhum", DEBTS=", ".join(plan["debts_no_diff"]) or "nenhum",
            ESTILO_CONFIG=", ".join(v for v in plan["estilo_config"].values() if v) or "nenhuma")
    tf.write_text(json.dumps(tasks, ensure_ascii=False, indent=1))
    novas = [t["id"] for t in tasks if (run / "prompts" / f"{t['id']}.md").exists()]
    print(f"tarefas={len(tasks)} fase={fase} ids={novas if len(novas) <= 12 else str(len(novas)) + ' (ver tasks.json)'}")

elif cmd == "check":
    tasks = {t["id"]: t for t in json.loads((run / "tasks.json").read_text())}
    bad = 0
    for i in sys.argv[3:]:
        f = pathlib.Path(tasks[i]["saida"])
        if not f.exists() or f.stat().st_size == 0: print("FALTA", i); bad += 1; continue
        try: d = json.loads(f.read_text())
        except Exception: print("INVALIDO", i, "(JSON)"); bad += 1; continue
        if (f.name == "risk.json") != isinstance(d, dict) or (f.name != "risk.json" and not isinstance(d, list)):
            print("INVALIDO", i, "(tipo)"); bad += 1
    if not bad: print("ok")

