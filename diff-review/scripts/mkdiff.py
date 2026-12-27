#!/usr/bin/env python3
"""Gera diff.patch e stat.txt do alvo, sem tocar no índice (nada de `git add -N`).
Uso: mkdiff.py <run_dir> [alvo...]
Alvo: vazio ou HEAD (padrão), staged, unstaged, intervalo (A..B, A...B), commit/branch, ou caminhos.
Arquivos novos não rastreados entram quando o alvo olha a árvore de trabalho (HEAD, unstaged, caminhos);
os ignorados pelo .gitignore ficam de fora. Sempre sem cor e sem diff externo (`--no-color --no-ext-diff`)."""
import os, pathlib, subprocess, sys

run = pathlib.Path(sys.argv[1])
alvo = sys.argv[2:] or ["HEAD"]
FLAGS = ["--no-color", "--no-ext-diff"]

def git(*a, ok=(0,)):
    r = subprocess.run(["git", *a], capture_output=True, text=True, errors="replace")
    if r.returncode not in ok:
        sys.exit(r.stderr.strip() or f"git {a[0]} falhou")
    return r.stdout

if alvo == ["staged"]: args, untracked = ["--cached"], None
elif alvo == ["unstaged"]: args, untracked = [], []
elif alvo == ["HEAD"]: args, untracked = ["HEAD"], []
elif all(os.path.exists(a) for a in alvo): args, untracked = ["HEAD", "--", *alvo], list(alvo)
else: args, untracked = alvo, None

diff = git("diff", *FLAGS, *args)
stat = git("diff", *FLAGS, "--stat", *args)
novos = []
if untracked is not None:
    lista = git("ls-files", "--others", "--exclude-standard", "-z", *(["--", *untracked] if untracked else [])).split("\0")
    novos = [f for f in lista if f]
    for f in novos:  # --no-index sai com 1 quando há diferença
        diff += git("diff", "--no-index", *FLAGS, "--", "/dev/null", f, ok=(0, 1))
        stat += f" {f} (novo, nao rastreado)\n"
(run / "diff.patch").write_text(diff)
(run / "stat.txt").write_text(stat)
print(f"diff.patch={len(diff.splitlines())} linhas nao_rastreados={len(novos)}")
