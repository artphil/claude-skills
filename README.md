# claude-skills

Minhas skills para o Claude Code. Cada pasta é uma skill, com um `SKILL.md` na raiz e, se precisar, arquivos de apoio em `references/`.

## Skills

| Skill | O que faz |
|-------|-----------|
| [`diff-review`](diff-review/SKILL.md) | Revisão do diff local (inclui arquivos novos ainda não rastreados), em qualquer linguagem, com funil de custo: vários Haiku varrem, Sonnet valida e Opus só entra em risco alto ou dúvida. Confere por script se a evidência existe, mantém um grafo ao vivo dos agentes e não roda testes nem build. Tem regras para Java, Python, JavaScript e GDScript, e `--fix` opcional. Usa scripts em Python 3. |
| [`dev`](dev/SKILL.md) | Fluxo de desenvolvimento para JavaScript, GDScript (Godot) e Python. Testes primeiro (vermelho primeiro em bugs), lê as tarefas prontas do backlog, propõe atualizar a spec quando uma decisão muda, delega microtasks por modelo (Haiku, Sonnet, Opus) em specs grandes, valida por importância, faz revisão final independente e entrega relatório curto com tabela de critérios. |
| [`grill-me`](grill-me/SKILL.md) | Interroga, uma pergunta por vez, para discutir uma ideia (jogo, site, programa, texto, livro ou documentação) e registrar em um brief amplo, descartável, em `.claude/brief/`. Parte de uma ideia nova ou de uma base (spec ou brief) e aprofunda assuntos pontuais. |
| [`spec`](spec/SKILL.md) | Mantém a spec permanente em `docs/spec/` (decisões finais, com GDD para jogos) a partir dos briefs, e gera o backlog de tarefas de uma parte em `.claude/backlog/<parte>/`. Discussões complexas são resolvidas com a `grill-me`. |
| [`sync-git`](sync-git/SKILL.md) | Sincroniza o repositório com o remoto: panorama primeiro (à frente, atrás, alterações), um único ok e então commit, `pull --ff-only` e push. Nunca força, não resolve conflito sozinho e não roda testes nem builds. |
| [`sync-notion`](sync-notion/SKILL.md) | Sincroniza arquivos do projeto com páginas do Notion, com base em `.claude/sync-notion.md` (hashes indicam o que mudou). Precisa do conector do Notion. |

## Ciclo de vida

| Pasta | Conteúdo | Vida |
|-------|----------|------|
| `.claude/brief/` | discussão (`grill-me`) | descartável |
| `docs/spec/` e `docs/gdd.md` (jogo, com seções grandes em `docs/gdd/`) | decisões finais (`spec`) | permanente e atualizável |
| `.claude/backlog/<parte>/` | tarefas de uma parte (`spec`), executadas pela `dev` | descartável |

Fluxo: `grill-me` (brief), `spec` (consolida na spec e gera o backlog), `dev` (executa e atualiza a spec quando uma decisão muda).

## Fluxogramas

Cada skill tem um fluxograma em [`docs/`](docs): [`dev`](docs/dev.md), [`grill-me`](docs/grill-me.md), [`spec`](docs/spec.md), [`sync-git`](docs/sync-git.md) e [`sync-notion`](docs/sync-notion.md).

## Instalação

O `sync-notion` precisa do conector do Notion ativo no Claude.

Skills globais (todos os projetos):

```bash
git clone https://github.com/artphil/claude-skills.git
cp -r claude-skills/{diff-review,dev,grill-me,spec,sync-git,sync-notion} ~/.claude/skills/
```

Skills de um projeto só:

```bash
mkdir -p <projeto>/.claude/skills
cp -r claude-skills/dev <projeto>/.claude/skills/
```

Dica: para receber atualizações com `git pull`, use um link simbólico em vez de copiar:

```bash
for s in diff-review dev grill-me spec sync-git sync-notion; do ln -s "$(pwd)/claude-skills/$s" ~/.claude/skills/$s; done
```

Depois é só chamar com `/dev` ou deixar o Claude carregar sozinho pela descrição.

## Estrutura

```
claude-skills/
├── README.md
├── LICENSE
├── docs/
│   ├── dev.md
│   ├── grill-me.md
│   ├── spec.md
│   ├── sync-git.md
│   └── sync-notion.md
├── diff-review/
│   ├── SKILL.md
│   ├── languages/
│   ├── references/
│   ├── scripts/
│   └── tests/
├── dev/
│   ├── SKILL.md
│   └── references/
│       ├── fluxo-agentes.md
│       ├── js.md
│       ├── godot.md
│       └── python.md
├── grill-me/
│   ├── SKILL.md
│   └── references/
│       └── tema.md
├── spec/
│   ├── SKILL.md
│   └── references/
│       ├── gdd.md
│       └── backlog.md
├── sync-git/
│   └── SKILL.md
└── sync-notion/
    └── SKILL.md
```

## Licença

[MIT](LICENSE)
