# Fluxograma: spec

Fonte: [`spec/SKILL.md`](../spec/SKILL.md)

```mermaid
flowchart TD
    A([Pedido de spec]) --> Q{"Fonte já indicada<br/>no pedido?"}
    Q -- não --> Q1["Perguntar a fonte de dados<br/>sugerir os briefs de .claude/brief/ com o estado<br/>e AGUARDAR a confirmação"]
    Q -- sim --> B
    Q1 --> Q2{Fonte escolhida}
    Q2 -- "brief ou documento" --> B
    Q2 -- "ideia nova" --> E4[Rodar grill-me em modo completo]
    Q2 -- "só a mensagem" --> E3["Montar brief da mensagem<br/>lacunas em Suposições"]
    E4 --> F
    E3 --> F

    B{"Já existe<br/>.claude/spec/slug/index.md?"}

    B -- sim --> R1["Retomada: perguntar o que mudou<br/>registrar no brief (Decisões tomadas)"]
    R1 --> R2["Comparar com a Origem das tarefas e discussões:<br/>partes, perguntas e briefs de tema novos entram no fluxo<br/>o resto não é duplicado"]
    R2 --> D

    B -- não --> F

    F[Ler o brief] --> G{"Cada parte tem objetivo claro,<br/>escopo fechado, Pronto quando verificável,<br/>sem decisão aberta e cabe em 1 sessão?"}
    G -- sim --> H["Vira tarefa<br/>(grande demais: dividir)"]
    G -- não --> I[Vira discussão no índice<br/>com a pergunta-chave e o que bloqueia]
    H --> J
    I --> J
    J["Salvar em .claude/spec/slug/<br/>index.md e 001-nome.md, 002-nome.md...<br/>(em retomada: só acrescentar)"] --> D

    D["Resposta curta: caminho do índice,<br/>tarefas criadas e discussões abertas"] --> K{Há discussão aberta?}
    K -- não --> Z([Fim])
    K -- sim --> K1[Oferecer resolver a que mais bloqueia]
    K1 --> K2{Usuário quer resolver agora?}
    K2 -- não --> Z
    K2 -- sim --> L{Tipo de discussão}

    L -- "simples" --> L1["Perguntar direto<br/>2 a 5 opções"]
    L -- "complexa" --> L2["Rodar grill-me em modo tema<br/>salva brief do tema e devolve resumo"]
    L1 --> L3[Resposta entra no escopo das tarefas resultantes]
    L2 --> L4["Gerar tarefas a partir do brief do tema<br/>(campo Origem)"]
    L3 --> L5["Apagar a discussão do índice<br/>só depois de salvar o resultado"]
    L4 --> L5
    L5 --> K
```

## Notas

- Estrutura gerada: `index.md` (discussões e tabela de tarefas) e um arquivo por tarefa.
- A tarefa guarda tipo, status (`pendente` ou `feita`), importância, modelo sugerido, origem, dependências, escopo e "Pronto quando". A skill `dev` lê esse formato.
- Fora de escopo nunca vira tarefa. Em retomada, tarefas existentes não são alteradas nem apagadas, e `feita` só é marcada quando o usuário disser que terminou.
- Não faz commit nem push.
