# Fluxograma: spec

Fonte: [`spec/SKILL.md`](../spec/SKILL.md)

Três pastas, três ciclos de vida:

| Pasta | Conteúdo | Vida |
|-------|----------|------|
| `.claude/brief/` | discussão (`grill-me`) | descartável |
| `docs/spec/<slug>/` e `docs/gdd.md` (jogo) | decisões finais | permanente e atualizável |
| `.claude/backlog/<slug>/<parte>/` | tarefas de uma parte | descartável |

```mermaid
flowchart TD
    A([Pedido]) --> Q{"Fonte já indicada<br/>no pedido?"}
    Q -- não --> Q1["Uma única chamada com as perguntas de entrada<br/>fonte (briefs com o estado via grep) e operação<br/>AGUARDAR a confirmação"]
    Q -- sim --> OP
    Q1 --> Q2{Fonte escolhida}
    Q2 -- "brief, spec ou documento" --> OP
    Q2 -- "ideia nova" --> G[Rodar grill-me em modo completo]
    Q2 -- "só a mensagem" --> M[Montar brief mínimo<br/>lacunas em Suposições]
    G --> OP
    M --> OP

    OP{"Operação<br/>(pelo pedido ou perguntando)"}
    OP -- consolidar --> C1
    OP -- backlog --> B1
    OP -- "os dois" --> C1

    subgraph CON [Consolidar: brief para spec]
        C1["Ler o brief por conteúdo<br/>só partes definidas e decisões tomadas"] --> C2["O que está em aberto<br/>vai para Pendências do índice"]
        C2 --> C3{É jogo?}
        C3 -- sim --> C4["Ler references/gdd.md<br/>medir tamanhos com wc e awk"]
        C3 -- não --> C5
        C4 --> C5
        C5["UMA aprovação: o que será escrito,<br/>local, GDD (criar ou atualizar)<br/>e divisão de seção (80 ou 300 linhas)<br/>AGUARDAR"] --> C6["Gravar: docs/gdd.md e docs/gdd/<br/>docs/spec/slug/index.md e area.md<br/>atualizar só as seções afetadas<br/>registrar rastreio no índice"]
        C6 --> C7[Oferecer descartar os briefs<br/>consolidados, só com ok explícito]
    end

    C7 --> N{Também backlog?}
    N -- sim --> B1
    N -- não --> Z

    subgraph BAC [Backlog: spec para tarefas de uma parte]
        B1[Ler references/backlog.md<br/>perguntar qual parte, se não dita] --> B2{"Parte tem pergunta<br/>em aberto?"}
        B2 -- "simples" --> B3[Perguntar direto]
        B2 -- "complexa" --> B4[Rodar grill-me em modo tema]
        B2 -- não --> B6
        B3 --> B5["Consolidar a resposta na spec<br/>(com aprovação)"]
        B4 --> B5
        B5 --> B6{Adiou algo?}
        B6 -- sim --> B7[Não gerar a tarefa dependente<br/>segue em Pendências]
        B6 -- não --> B8
        B7 --> B8["Gerar tarefas só de decisões finais<br/>Origem aponta para a seção da spec"]
        B8 --> B9["Gravar em paralelo, numa mensagem:<br/>.claude/backlog/slug/parte/<br/>index.md e 001-nome.md..."]
    end

    B9 --> Z["Resposta curta: o que foi gravado<br/>e pendências abertas"]
    Z --> Y([Fim])
```

## Notas

- A spec é documento final: sem discussão, sem alternativas descartadas, sem perguntas. O GDD só tem decisões tomadas.
- O `docs/gdd.md` sempre existe como mapa. Seção com mais de 80 linhas, ou `gdd.md` com mais de 300, é extraída para `docs/gdd/<secao>.md` (resumo e link no `gdd.md`); arquivo extraído com mais de 200 linhas vira índice de subseções. A divisão só ocorre com aprovação.
- Custo: o `SKILL.md` é enxuto; GDD e backlog ficam em `references/` e só são lidos quando a operação pede. Estado dos briefs e `Origem` das tarefas vêm de `grep`, sem abrir os arquivos.
- Retomada de backlog: seções novas ou alteradas da spec geram tarefas novas; as existentes não são alteradas nem apagadas, e `feita` só é marcada quando o usuário disser.
- Com todas as tarefas `feita`, oferece descartar a pasta do backlog (só com ok explícito).
- A `dev` lê o backlog e propõe atualizar a spec quando uma decisão muda.
- Não faz commit nem push.
