# claude-skills

Minhas skills para o Claude Code. Cada pasta é uma skill, com um `SKILL.md` na raiz e, se precisar, arquivos de apoio em `references/`.

## Skills

| Skill | O que faz |
|-------|-----------|
| [`dev`](dev/SKILL.md) | Fluxo de desenvolvimento para JavaScript, GDScript (Godot) e Python. Testes primeiro, microtasks delegadas por modelo (Haiku, Sonnet, Opus), validação por importância e relatório curto. |

## Instalação

Skills globais (todos os projetos):

```bash
git clone https://github.com/artphil/claude-skills.git
cp -r claude-skills/dev ~/.claude/skills/dev
```

Skills de um projeto só:

```bash
cp -r claude-skills/dev <projeto>/.claude/skills/dev
```

Dica: para receber atualizações com `git pull`, use um link simbólico em vez de copiar:

```bash
ln -s "$(pwd)/claude-skills/dev" ~/.claude/skills/dev
```

Depois é só chamar com `/dev` ou deixar o Claude carregar sozinho pela descrição.

## Estrutura

```
claude-skills/
├── README.md
├── LICENSE
└── dev/
    ├── SKILL.md
    └── references/
        ├── js.md
        ├── godot.md
        └── python.md
```

## Licença

[MIT](LICENSE)
