# claude-skills

Minhas skills para o Claude Code. Cada pasta é uma skill, com um `SKILL.md` na raiz e, se precisar, arquivos de apoio em `references/`.

## Skills

| Skill | O que faz |
|-------|-----------|
| [`dev`](dev/SKILL.md) | Fluxo de desenvolvimento para JavaScript, GDScript (Godot) e Python. Testes primeiro (vermelho primeiro em bugs), lê as tarefas prontas da `spec`, delega microtasks por modelo (Haiku, Sonnet, Opus) em specs grandes, valida por importância, faz revisão final independente e entrega relatório curto com tabela de critérios. |
| [`grill-me`](grill-me/SKILL.md) | Interroga, uma pergunta por vez, para transformar uma ideia crua (jogo, site, programa, texto ou documentação) em um documento amplo: GDD para jogo, PRD para site e programa, outline para texto, plano para documentação ou brief genérico (padrão em `.claude/brief/`). Também continua ou deriva de um documento existente e aprofunda um assunto (atualizando a seção ou extraindo para um arquivo), a pedido do usuário ou da `spec`. |
| [`spec`](spec/SKILL.md) | Transforma o brief em tarefas executáveis (um arquivo cada) e em discussões para o que ainda não está definido, em `.claude/spec/<slug>/`. Discussões complexas são resolvidas com a `grill-me`. |
| [`sync-notion`](sync-notion/SKILL.md) | Sincroniza arquivos do projeto com páginas do Notion, com base em `.claude/sync-notion.md` (hashes indicam o que mudou). Precisa do conector do Notion. |

## Fluxogramas

Cada skill tem um fluxograma em [`docs/`](docs): [`dev`](docs/dev.md), [`grill-me`](docs/grill-me.md), [`spec`](docs/spec.md) e [`sync-notion`](docs/sync-notion.md).

## Instalação

O `sync-notion` precisa do conector do Notion ativo no Claude.

Skills globais (todos os projetos):

```bash
git clone https://github.com/artphil/claude-skills.git
cp -r claude-skills/{dev,grill-me,spec,sync-notion} ~/.claude/skills/
```

Skills de um projeto só:

```bash
mkdir -p <projeto>/.claude/skills
cp -r claude-skills/dev <projeto>/.claude/skills/
```

Dica: para receber atualizações com `git pull`, use um link simbólico em vez de copiar:

```bash
for s in dev grill-me spec sync-notion; do ln -s "$(pwd)/claude-skills/$s" ~/.claude/skills/$s; done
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
│   └── sync-notion.md
├── dev/
│   ├── SKILL.md
│   └── references/
│       ├── fluxo-agentes.md
│       ├── js.md
│       ├── godot.md
│       └── python.md
├── grill-me/
│   └── SKILL.md
├── spec/
│   └── SKILL.md
└── sync-notion/
    └── SKILL.md
```

## Licença

[MIT](LICENSE)
