---
name: spec
description: Mantém a spec permanente do projeto (decisões finais, com GDD quando for jogo) a partir dos briefs de discussão e gera o backlog de tarefas de uma parte. Use quando o usuário pedir spec, consolidar decisões, criar ou atualizar o GDD, planejar, quebrar em tarefas, montar o backlog de uma parte ou retomar. Não use para pedido de código pontual ou tarefa já definida.
---

# spec

Mantém a spec do projeto e gera backlogs. Três pastas, três ciclos de vida:

| Pasta | Conteúdo | Vida |
|-------|----------|------|
| `.claude/brief/` | discussão, escrita pela `grill-me` | descartável |
| `docs/spec/<slug>/` | decisões finais (GDD se for jogo) | permanente e atualizável |
| `.claude/backlog/<slug>/<parte>/` | tarefas de uma parte | descartável |

Fluxo: brief, **consolidar** na spec, **backlog** de uma parte, `dev`. As duas operações podem ser encadeadas.

## Entrada

- **Sempre pergunte qual é a fonte de dados**, uma pergunta (2 a 5 opções, a recomendada primeiro, mais "Outro"), e só siga depois da resposta. Nunca assuma uma fonte, nem quando houver um único brief. Se o usuário já indicou a fonte no pedido (um caminho, ou "só gera"), isso é a resposta: não pergunte de novo.
- **Opções:**
  - Os `.md` da raiz de `.claude/brief/` (subpastas são briefs de tema), cada um com o estado (partes definidas e em aberto; se já foi consolidado na spec). Com um único brief, ele é a opção recomendada, mas aguarda confirmação. Com vários, recomende o que tem partes ainda não consolidadas.
  - A spec existente em `docs/spec/<slug>/`: para atualizar ou gerar um backlog.
  - Outro documento: o usuário informa o caminho em "Outro".
  - Uma ideia nova: rodar a `grill-me` (modo completo) antes.
  - Só a mensagem: montar um brief mínimo do que o usuário escreveu, sem interrogatório (lacunas em Suposições).
- Defina a operação pelo pedido ("consolidar", "atualizar o GDD" ou "backlog", "tarefas"). Se não estiver claro, pergunte: consolidar na spec, gerar backlog de uma parte, ou os dois em sequência.
- Leia o brief por **conteúdo**, em qualquer formato: escopo mínimo, fora de escopo, prioridades, restrições e riscos, e cada seção de parte com `Estado: definida | em aberto`. Se uma seção tiver um link `Detalhes:` para um arquivo de aprofundamento, leia o arquivo também.

## Consolidar (brief para spec)

Passa as **decisões finais** do brief para a spec. A spec é documento final: sem discussão, sem alternativas descartadas, sem perguntas, em frases afirmativas no presente.

- Só entram partes `definida` e Decisões tomadas. O que está em aberto não entra: vai para `## Pendências` do índice da spec, com o link para o brief.
- Antes de gravar, mostre o que será escrito (uma linha por arquivo e seção, marcando o que é novo e o que muda uma decisão existente) e **aguarde aprovação**.
- Atualização: altere só as seções afetadas. Decisão que muda substitui a anterior (o histórico fica no git). Avise o que muda antes de gravar.
- Estrutura:

```
docs/spec/<slug>/index.md   visão, decisões gerais, mapa dos arquivos, pendências, rastreio
docs/spec/<slug>/gdd.md     só jogo: documento final de design
docs/spec/<slug>/<area>.md  decisões de implementação por área (ex: arquitetura, dados, ui)
```

- **Rastreio:** o `index.md` tem uma tabela `Seção | Brief de origem` para saber o que já foi consolidado e o que é novo em um brief. Assim o GDD e as áreas não carregam referências de discussão.
- **Local:** padrão `docs/spec/<slug>/` (versionada, fora de `.claude/`). Ao criar, pergunte uma vez se mantém ou muda. Fora de repositório, pergunte onde salvar.
- **Jogo:** proponha criar ou atualizar o `gdd.md` e aguarde a resposta. Outros tipos usam só `index.md` e áreas.
- Depois de consolidar, ofereça descartar os briefs que viraram spec por inteiro. **Só apague com o ok explícito**, e diga o que será apagado.

### GDD

Documento final e enxuto. Só decisões tomadas; parte sem decisão não aparece (fica em Pendências do índice). Sem `Estado`, sem "em aberto".

```markdown
# <Nome do jogo>: GDD

## Visão
Conceito, pilares, público, plataforma.

## Loop central
## Mecânicas e controles
## Progressão
## Economia
## Conteúdo
## Interface e fluxo de telas
## Arte e áudio
## Tecnologia
## Monetização
## Salvamento
## Escopo
MVP, fora de escopo, prioridades.
```

Inclua só as seções com decisão; acrescente outras quando o projeto pedir.

## Backlog (spec para tarefas)

Gera as tarefas de **uma parte** do projeto.

- Pergunte qual parte (as áreas e seções da spec; recomende a de maior prioridade sem backlog).
- Só gera tarefas de decisões finais da spec. Se a parte tem pergunta em aberto, resolva antes: **simples**, pergunte direto (2 a 5 opções); **complexa**, rode a `grill-me` em modo tema, e depois consolide a resposta na spec (com aprovação). Se o usuário adiar, não gere a tarefa que depende disso; ela segue em Pendências.
- Uma parte vira **tarefa** só se tiver: objetivo claro, escopo fechado, "Pronto quando" verificável, nenhuma decisão aberta e tamanho de uma sessão focada. Tarefa grande demais: divida. Fora de escopo nunca vira tarefa; prioridades definem a ordem.
- Salve em `<raiz>/.claude/backlog/<slug>/<parte>/` (fora de repositório, pergunte onde).

### Arquivo de tarefa

```markdown
# <Título curto no imperativo>

- **Tipo:** Desenvolver | Escrever
- **Status:** pendente | feita
- **Importância:** baixa | média | alta
- **Modelo sugerido:** Haiku | Sonnet | Opus | n/a
- **Origem:** docs/spec/<slug>/<arquivo> > <seção>
- **Depende de:** <números> | nenhuma

## Escopo
<o que entra e o que não entra>

## Pronto quando
- <critério verificável>
```

Pronto quando é verificável sem interpretação. Ex.: "o jogador move o personagem com as setas e colide com paredes"; "texto de ~800 palavras cobrindo A, B e C". Evite "melhorar" e "ficar bom".

Modelo: Haiku para mecânico e de baixo risco, Sonnet para lógica comum, Opus para arquitetura ou parte delicada. `n/a` em Escrever. Importância e modelo alimentam o planejamento da skill `dev`.

### Índice do backlog

```markdown
# <Parte> (<slug>)

**Spec:** docs/spec/<slug>/<arquivo>

## Tarefas
| # | Tarefa | Status | Depende de |
|---|--------|--------|------------|
| 001 | <título> | pendente | nenhuma |
```

### Retomada

Se o backlog da parte já existe, pergunte uma vez: "o que mudou ou o que você aprendeu desde a última vez?". Compare a spec com a Origem das tarefas: seções novas ou alteradas sem tarefa geram tarefas novas. Não altere nem apague as existentes; marque `feita` só quando o usuário disser que terminou.

Quando todas as tarefas estiverem `feita`, ofereça descartar a pasta do backlog. Só apague com o ok explícito.

## Salvar

- Numere as tarefas em sequência (001, 002...).
- Sem commit nem push.

## Resposta final

Curta: o que foi gravado (arquivos da spec e do backlog), pendências abertas e, se houver, a mais importante para resolver. Não repita o conteúdo no chat.
