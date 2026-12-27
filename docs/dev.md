# Fluxograma: dev

Fontes: [`dev/SKILL.md`](../dev/SKILL.md) e [`dev/references/fluxo-agentes.md`](../dev/references/fluxo-agentes.md)

## Fluxo principal

```mermaid
flowchart TD
    A([Início]) --> B{"Existe backlog em<br/>.claude/backlog/slug/parte?"}
    B -- sim --> B1["Ler só o índice do backlog<br/>oferecer tarefas prontas<br/>abrir só as escolhidas e a seção da spec (Origem)"]
    B1 --> B2{"Pendência da spec bloqueia<br/>o que quero fazer?"}
    B2 -- sim --> B3[Avisar e sugerir a skill spec]
    B2 -- não --> C
    B3 --> C
    B -- não --> B4{Há contexto?}
    B4 -- não --> B5[Perguntar contexto]
    B4 -- sim --> C
    B5 --> C
    C["Perguntar modo de execução<br/>(junto com o contexto, se faltar,<br/>em uma única chamada)"] --> D{Tamanho}

    D -- "pequena (até 6 arquivos)" --> T
    D -- "grande ou ambígua" --> AG

    AG["Fluxo com agentes<br/>(ver diagrama abaixo)"] --> L

    T{É correção de bug?}
    T -- sim --> T1["Vermelho primeiro:<br/>teste reproduz o bug e falha<br/>guardar a mensagem de falha"]
    T -- não --> T2[Escrever teste dos critérios]
    T1 --> T3
    T2 --> T3["Confirmar que falha pelo motivo certo<br/>(modo perguntando: indicar o comando)"]
    T3 --> T4[Implementar até passar]
    T4 --> T5{Divergência com<br/>a spec ou código?}
    T5 -- sim --> T6[Parar e levar a divergência a mim]
    T6 --> T6B["Após minha decisão: propor atualizar<br/>a seção da spec (e o GDD)<br/>gravar só com aprovação"]
    T6B --> T4
    T5 -- não --> T7["Sugerir /code-review<br/>em sessão nova"]
    T7 --> L

    L["Relatório final curto<br/>tabela de critérios, testes, arquivos,<br/>pendências e comando para validar"] --> M{Veio de uma<br/>tarefa da spec?}
    M -- sim --> M1[Perguntar se marca como feita<br/>todas feitas: sugerir descartar o backlog]
    M -- não --> Z
    M1 --> Z([Fim])
```

## Fluxo com agentes (spec grande ou ambígua)

```mermaid
flowchart TD
    P["Planejamento (Opus)<br/>decisões do dono, microtasks<br/>e testes globais"] --> P1[Gravar .claude/dev-estado.md]
    P1 --> P2{Há decisões<br/>do dono?}
    P2 -- sim --> P3[Aguardar minha resposta]
    P3 --> E
    P2 -- não --> E
    E["Execução por onda<br/>1 agente por microtask<br/>(paralelo só com arquivos disjuntos)"] --> E1[Executor roda só o teste dele]
    E1 --> E2{Divergência de spec?}
    E2 -- sim --> E3[Volta ao coordenador, que leva a mim]
    E3 --> E
    E2 -- não --> V{Importância}

    V -- alta --> VA["Opus revisa com repositório<br/>(cópia descartável e mutantes)"]
    V -- média --> VM[Opus revisa em lote, só diff]
    V -- baixa --> VB{Testes passam e<br/>diff bate com critérios?}
    VA --> R{Bloqueia?}
    VM --> R
    VB -- sim --> OK
    VB -- não --> R
    R -- não --> OK[Microtask aprovada]
    R -- sim --> C1{Já fez 2 ciclos?}
    C1 -- não --> FX["Mesmo executor corrige<br/>(1º ciclo ruim de teste: escala o modelo)"]
    FX --> V
    C1 -- sim --> PD[Registrar como pendência]

    OK --> S{Onda concluída?}
    PD --> S
    S -- "faltam microtasks" --> E
    S -- sim --> SU[Coordenador roda a suíte completa]
    SU --> RF["Revisão final independente<br/>Opus com contexto limpo<br/>recebe só diff total e spec"]
    RF --> RG{Problemas reais?}
    RG -- sim --> RH["1 ciclo de correção<br/>no executor da microtask"]
    RG -- não --> FIM
    RH --> FIM["Sobras viram pendência<br/>no relatório"]
```

## Notas

- O modo de execução vale para a conversa toda e é repassado aos agentes.
- Em qualquer modo, nunca rodar deploy, `git commit`, `git push`, `npm install` nem `--fix` automático sem pedido.
- Escopo fechado: funcionalidade a mais vira decisão na spec e tarefa no backlog.
- Itens de estilo na revisão não geram ciclo: o executor resolve tudo no fim, sem nova revisão.
