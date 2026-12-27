---
name: spec
description: Mantém a spec permanente do projeto (decisões finais, com GDD quando for jogo) a partir dos briefs de discussão e gera o backlog de tarefas de uma parte. Use quando o usuário pedir spec, consolidar decisões, criar ou atualizar o GDD, planejar, quebrar em tarefas, montar o backlog de uma parte ou retomar. Não use para pedido de código pontual ou tarefa já definida.
---

# spec

Mantém a spec do projeto e gera backlogs. Três pastas, três ciclos de vida:

| Pasta | Conteúdo | Vida |
|-------|----------|------|
| `.claude/brief/` | discussão, escrita pela `grill-me` | descartável |
| `docs/spec/` e, se for jogo, `docs/gdd.md` | decisões finais | permanente e atualizável |
| `.claude/backlog/<parte>/` | tarefas de uma parte | descartável |

Fluxo: brief, **consolidar** na spec, **backlog** de uma parte, `dev`. As duas operações podem ser encadeadas.

## Entrada

**Faça as perguntas de entrada em uma única chamada** (AskUserQuestion aceita até 4 perguntas por chamada), e só siga depois da resposta. Nunca assuma a fonte, nem quando houver um único brief. O que o pedido já respondeu (um caminho, "só gera", "consolidar", "backlog") não é perguntado.

- **Fonte** (2 a 5 opções, a recomendada primeiro, mais "Outro"):
  - Os `.md` da raiz de `.claude/brief/` (subpastas são briefs de tema), cada um com o estado. Com um único brief, ele é o recomendado, mas aguarda confirmação. Com vários, recomende o que tem partes ainda não consolidadas.
  - A spec existente em `docs/spec/`: para atualizar ou gerar backlog.
  - Outro documento: o usuário informa o caminho em "Outro".
  - Uma ideia nova: rodar a `grill-me` (modo completo) antes.
  - Só a mensagem: brief mínimo do que o usuário escreveu, sem interrogatório (lacunas em Suposições).
- **Operação**, se o pedido não deixar claro: consolidar na spec, gerar backlog de uma parte, ou os dois em sequência.

**Estado dos briefs pelo shell, sem abrir cada um** (o custo não deve crescer com o número de briefs):

```bash
grep -c "^Estado: definida" .claude/brief/*.md
grep -c "^Estado: em aberto" .claude/brief/*.md
```

Quais já foram consolidados: leia só a tabela de rastreio de `docs/spec/index.md`.

Leia o brief escolhido por **conteúdo**, em qualquer formato: escopo mínimo, fora de escopo, prioridades, restrições e riscos, e cada seção de parte com `Estado: definida | em aberto`. Se uma seção tiver um link `Detalhes:`, leia o arquivo também.

## Consolidar (brief para spec)

Passa as **decisões finais** do brief para a spec. A spec é documento final: sem discussão, sem alternativas descartadas, sem perguntas, em frases afirmativas no presente.

- Só entram partes `definida` e Decisões tomadas. O que está em aberto vai para `## Pendências` do índice da spec, com o link para o brief.
- **Uma aprovação só**, antes de gravar: mostre o que será escrito (uma linha por arquivo e seção, marcando o que é novo e o que muda uma decisão existente), o local, o GDD (criar ou atualizar, se for jogo) e a divisão de seção, se houver. Opções: aprovar tudo, aprovar sem o GDD, ajustar. Nada é gravado antes.
- Atualização: altere só as seções afetadas. Decisão que muda substitui a anterior (o histórico fica no git).
- Estrutura:

```
docs/spec/index.md   visão, decisões gerais, mapa dos arquivos, pendências, rastreio
docs/spec/<area>.md  decisões de implementação por área (ex: arquitetura, dados, ui)
docs/gdd.md                 só jogo: documento final de design (sempre este caminho)
docs/gdd/<secao>.md         só jogo: seções grandes extraídas do gdd.md
```

O GDD fica fora de `docs/spec/` (um jogo por repositório); o `index.md` aponta para ele no mapa dos arquivos. Outros tipos usam só `index.md` e áreas.

- **Rastreio:** o `index.md` tem uma tabela `Seção | Brief de origem`, para saber o que já foi consolidado e o que é novo em um brief. O GDD e as áreas não carregam referências de discussão.
- **Local:** padrão `docs/spec/` (versionada, fora de `.claude/`), mostrado na aprovação, onde o usuário pode mudar. O GDD é sempre `docs/gdd.md`. Fora de repositório, pergunte onde salvar.
- **Um projeto por repositório** é o normal, então os caminhos não têm nome de projeto. **Exceção:** se o repositório tiver dois ou mais projetos, ou já existir uma pasta por projeto (`docs/spec/<projeto>/`), pergunte uma vez o nome e use `docs/spec/<projeto>/` e `.claude/backlog/<projeto>/<parte>/` daí em diante.
- **GDD:** ao consolidar um jogo, leia `references/gdd.md` (modelo, tamanho e divisão).
- Depois de consolidar, ofereça descartar os briefs que viraram spec por inteiro (ver "Descarte").

## Backlog

Gera as tarefas de **uma parte** a partir de decisões finais da spec. Ao gerar ou retomar, leia `references/backlog.md` (geração, formato da tarefa, índice e retomada).

## Descarte

Briefs consolidados e backlogs concluídos são descartáveis. **Só apague com o ok explícito**, dizendo o que será apagado.

## Resposta final

Curta: o que foi gravado (arquivos da spec e do backlog), pendências abertas e, se houver, a mais importante para resolver. Sem commit nem push. Não repita o conteúdo no chat.
