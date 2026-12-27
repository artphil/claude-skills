#!/usr/bin/env python3
"""Pré-filtro mecânico do diff (sem agente).
Uso: prefilter.py <run_dir>
Lê diff.patch e grava diff.filtrado.patch sem hunks que só mexem em imports, package,
linhas em branco ou espaços. Imprime linhas antes/depois e arquivos que ficaram vazios.
"""
import pathlib, re, sys

run = pathlib.Path(sys.argv[1])
raw = (run / "diff.patch").read_text(errors="replace")
JAVA = re.compile(r"^\s*(import\s+(static\s+)?[\w.*$]+;|package\s+[\w.]+;)\s*$")
PY = re.compile(r"^\s*(import\s+[\w., ]+|from\s+[\w.]+\s+import\s+[\w*, ()]+)\s*$")
JS = re.compile(r"^\s*import\s+(.*\s+from\s+)?['\"].*['\"];?\s*$")
# Para suportar outra linguagem, acrescente a extensão aqui (ver languages/_index.md).
IMPORT_BY_EXT = {".java": JAVA, ".py": PY, **{e: JS for e in (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx")}}
BLANK = re.compile(r"^\s*$")
BINARY = re.compile(r"(?m)^(Binary files .* differ|GIT binary patch)$")

def split_files(text):
    parts = re.split(r"(?m)^(?=diff --git )", text)
    return [p for p in parts if p.strip()]

def split_hunks(block):
    head, *hunks = re.split(r"(?m)^(?=@@ )", block)
    return head, hunks

def trivial(hunk, imp):
    """Hunk trivial: só linhas em branco, imports adicionados e package. Import REMOVIDO fica
    no diff, pois pode ainda estar em uso (erro real que o ângulo bugs precisa ver)."""
    body = [l for l in hunk.splitlines()[1:] if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    if not body: return False
    for l in body:
        t = l[1:]
        if BLANK.match(t): continue
        if l[0] == "+" and imp and imp.match(t): continue
        return False
    return True

out, empty, nbin = [], [], 0
for blk in split_files(raw):
    if BINARY.search(blk):
        nbin += 1
        continue
    head, hunks = split_hunks(blk)
    m = re.search(r"b/(\S+)", head)
    imp = IMPORT_BY_EXT.get(pathlib.Path(m.group(1)).suffix.lower()) if m else None
    keep = [h for h in hunks if not trivial(h, imp)]
    if keep:
        out.append(head + "".join(keep))
    else:
        m = re.search(r"b/(\S+)", head); empty.append(m.group(1) if m else "?")
res = "".join(out)
(run / "diff.filtrado.patch").write_text(res)
count = lambda t: sum(1 for l in t.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---")))
print(f"linhas_alteradas antes={count(raw)} depois={count(res)} arquivos_removidos={len(empty)} binarios_ignorados={nbin}")
for f in empty: print("  removido:", f)

