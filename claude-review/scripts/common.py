"""Funções compartilhadas por consolidate.py e metrics.py."""
import glob, json, pathlib, sys

def norm_conf(v):
    """Converte confiança para número 0-100. Aceita 0-1, 0-100 e alta/media/baixa."""
    if isinstance(v, str):
        m = {"alta": 80, "media": 50, "média": 50, "baixa": 20}
        if v.strip().lower() in m: return m[v.strip().lower()]
        try: v = float(v.replace("%", ""))
        except ValueError: return 50
    if isinstance(v, bool) or not isinstance(v, (int, float)): return 50
    return v * 100 if 0 <= v <= 1 else float(v)

import re, unicodedata

def norm_path(p):
    """Remove './' inicial e barras duplicadas para que o mesmo arquivo case entre agentes."""
    p = str(p).replace("\\", "/")
    while p.startswith("./"): p = p[2:]
    return re.sub(r"/{2,}", "/", p)

_STOP = set("para como mais sobre entre desde quando entao pelo pela sendo esta esse essa deste desta aquele isso apenas ainda nunca sempre possui ficam fica onde cada todo toda sem com uma que nao nos das dos foi ser tem sao este".split())

def tokens(text):
    """Palavras significativas (sem acento, minúsculas, sem stopwords) para comparar descrições."""
    s = unicodedata.normalize("NFD", str(text).lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return {w for w in re.findall(r"[a-z_][a-z0-9_]{3,}", s) if w not in _STOP}

def jaccard(a, b):
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) / max(1, len(ta | tb))

SEV = {"alto": "alta", "alta": "alta", "medio": "media", "media": "media", "médio": "media", "média": "media", "baixo": "baixa", "baixa": "baixa"}

def load_list(run, pattern, required=("arquivo",)):
    """Lê listas de dicts; ignora (com aviso) arquivos inválidos e itens sem os campos obrigatórios."""
    out = []
    for f in sorted(glob.glob(str(pathlib.Path(run) / pattern))):
        try: data = json.loads(pathlib.Path(f).read_text())
        except Exception as e:
            print("aviso: JSON inválido em", f, e, file=sys.stderr); continue
        if not isinstance(data, list):
            print("aviso: esperado lista em", f, file=sys.stderr); continue
        for it in data:
            if isinstance(it, dict) and all(k in it for k in required):
                it["arquivo"] = norm_path(it["arquivo"])
                if "confianca" in it: it["confianca"] = norm_conf(it["confianca"])
                if isinstance(it.get("severidade"), str): it["severidade"] = SEV.get(it["severidade"].strip().lower(), it["severidade"])
                if isinstance(it.get("veredito"), str): it["veredito"] = it["veredito"].strip().lower()
                out.append(it)
            else: print("aviso: item inválido ignorado em", f, file=sys.stderr)
    return out

def rank(path):
    n = pathlib.Path(path).name
    return 3 if n.startswith("O") else 2 if n.startswith("VG") else 1

def load_results(run):
    """Resultados deduplicados por id: opus (O*) sobrescreve lacunas (VG*) que sobrescrevem validação (V*)."""
    best = {}; anon = []
    for f in sorted(glob.glob(str(pathlib.Path(run) / "results/*.json")), key=lambda p: (rank(p), p)):
        for it in load_list(run, str(pathlib.Path(f).relative_to(run)), required=("arquivo", "veredito")):
            if "id" in it: best[it["id"]] = it
            else: anon.append(it)
    return list(best.values()) + anon


def _norm_ws(s):
    return re.sub(r"\s+", " ", str(s)).strip()

def _fragments(evid):
    """Trechos literais da evidência (o agente pode separar com '...' ou reticências); ignora curtos demais."""
    parts = [_norm_ws(x) for x in re.split(r"\.{3,}|…", str(evid))]
    return [x for x in parts if len(x) >= 4]

def diff_ranges(diff_text):
    """{arquivo: [(ini, fim), ...]} das linhas do lado novo de cada hunk."""
    out, cur = {}, None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            m = re.match(r"\+\+\+ b/(.+)", line)
            cur = norm_path(m.group(1)) if m else None  # +++ /dev/null (arquivo removido): hunk não é de ninguém
            if cur: out.setdefault(cur, [])
            continue
        h = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if h and cur is not None:
            a = int(h.group(1)); n = int(h.group(2) or 1); out[cur].append((a, a + max(n, 1) - 1))
    return out

def check_evidencia(c, raiz, diff_text, ranges=None):
    """Confere por script, sem agente, se a evidência literal existe. Retorna (ok, flag).
    ok False: a evidência não aparece no arquivo nem no diff (candidato descartado antes da validação).
    flag: None | 'evidencia_fora_das_linhas' | 'fora_do_hunk' (informativos; o validador decide)."""
    frags = _fragments(c.get("evidencia", ""))
    if not frags: return False, "sem_evidencia"
    f = pathlib.Path(raiz) / c["arquivo"]
    try: lines = f.read_text(errors="replace").splitlines()
    except Exception: lines = None
    diff_n = _norm_ws(diff_text)
    full = _norm_ws("\n".join(lines)) if lines is not None else ""
    if not all(fr in full or fr in diff_n for fr in frags): return False, "evidencia_inexistente"
    flag = None
    s = str(c.get("linhas", "0")).replace(" ", "").split("-")
    try: a, b = int(s[0]), int(s[-1])
    except ValueError: a = b = 0
    if lines is not None and a > 0:
        win = _norm_ws("\n".join(lines[max(0, a - 6): b + 5]))
        if not all(fr in win or fr in diff_n for fr in frags): flag = "evidencia_fora_das_linhas"
    if a > 0 and ranges is not None:
        rs = ranges.get(norm_path(c["arquivo"]))
        if rs is not None and not any(a <= r2 + 3 and b >= r1 - 3 for r1, r2 in rs): flag = flag or "fora_do_hunk"
    return True, flag

