# Linguagens suportadas

O `P0` usa esta tabela para classificar cada arquivo do diff. Arquivo cuja extensão não está aqui
é `outros`: recebe só os ângulos genéricos do SKILL.md, sem arquivo de linguagem.

| Linguagem | Extensões | Arquivo |
|---|---|---|
| java | `.java` | `languages/java.md` |
| python | `.py` | `languages/python.md` |
| javascript | `.js` `.jsx` `.mjs` `.cjs` `.ts` `.tsx` | `languages/javascript.md` |
| gdscript | `.gd` | `languages/gdscript.md` |

## Como adicionar uma linguagem
1. Crie `languages/<nome>.md` com as seções do modelo abaixo.
2. Acrescente uma linha na tabela acima.
3. **Obrigatório para o ângulo `testes` e `estilo`:** em `scripts/plan.py`, acrescente a linguagem a `TEST_PATTERNS` (regex dos arquivos de teste) e a `STYLE_FILES` (arquivos de config de estilo). Sem isso a linguagem nunca detecta testes nem ganha esses ângulos.
4. (Opcional) Se a linguagem tem imports triviais para o pré-filtro, acrescente a extensão em `IMPORT_BY_EXT` no `scripts/prefilter.py`.

## Modelo de arquivo de linguagem
- `## Arquivos de teste`: como reconhecer arquivos de teste.
- `## Padrão de testes`: convenções que o ângulo `testes` deve exigir.
- `## Estilo`: configs que o ângulo `estilo` compara com o diff (nome do arquivo ou chave), sem executar nada.
- `## Armadilhas (bugs)`: erros típicos da linguagem para o ângulo `bugs`.
- `## Segurança`: pontos específicos para o ângulo `seguranca`.
- `## Comandos de teste`: comandos que o relatório sugere ao usuário, sem executá-los.

Regras do projeto (`CLAUDE.md`, skills do projeto) **prevalecem** sobre estes arquivos.

