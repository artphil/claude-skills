# Fluxograma: spec

Fonte: [`spec/SKILL.md`](../spec/SKILL.md)

Três pastas, três ciclos de vida:

| Pasta | Conteúdo | Vida |
|-------|----------|------|
| `.claude/brief/` | discussão (`grill-me`) | descartável |
| `docs/spec/<slug>/` | decisões finais, GDD se for jogo | permanente e atualizável |
| `.claude/backlog/<slug>/<parte>/` | tarefas de uma parte | descartável |

```mermaid
flowchart TD
    A([Pedido]) --> Q{"Fonte já indicada<br/>no pedido?"}
    Q -- não --> Q1["Perguntar a fonte de dados<br/>sugerir os briefs com o estado<br/>e AGUARDAR a confirmação"]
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
        C3 -- sim --> C4[Propor criar ou atualizar o gdd.md]
        C3 -- não --> C5
        C4 --> C5["Mostrar o que será escrito<br/>(novo e o que muda decisão)<br/>AGUARDAR aprovação"]
        C5 --> C6["Gravar em docs/spec/slug/<br/>index.md, gdd.md, area.md<br/>atualizar só as seções afetadas<br/>registrar rastreio no índice"]
        C6 --> C7[Oferecer descartar os briefs<br/>consolidados, só com ok explícito]
    end

    C7 --> N{Também backlog?}
    N -- sim --> B1
    N -- não --> Z

    subgraph BAC [Backlog: spec para tarefas de uma parte]
        B1[Perguntar qual parte] --> B2{"Parte tem pergunta<br/>em aberto?"}
        B2 -- "simples" --> B3[Perguntar direto]
        B2 -- "complexa" --> B4[Rodar grill-me em modo tema]
        B2 -- não --> B6
        B3 --> B5["Consolidar a resposta na spec<br/>(com aprovação)"]
        B4 --> B5
        B5 --> B6{Adiou algo?}
        B6 -- sim --> B7[Não gerar a tarefa dependente<br/>segue em Pendências]
        B6 -- não --> B8
        B7 --> B8["Gerar tarefas só de decisões finais<br/>Origem aponta para a seção da spec"]
        B8 --> B9["Salvar em .claude/backlog/slug/parte/<br/>index.md e 001-nome.md..."]
    end

    B9 --> Z["Resposta curta: o que foi gravado<br/>e pendências abertas"]
    Z --> Y([Fim])
```

## Notas

- A spec é documento final: sem discussão, sem alternativas descartadas, sem perguntas. O GDD só tem decisões tomadas.
- Retomada de backlog: seções novas ou alteradas da spec geram tarefas novas; as existentes não são alteradas nem apagadas, e `feita` só é marcada quando o usuário disser.
- Com todas as tarefas `feita`, oferece descartar a pasta do backlog (só com ok explícito).
- A `dev` lê o backlog e propõe atualizar a spec quando uma decisão muda.
- Não faz commit nem push.
