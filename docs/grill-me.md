# Fluxograma: grill-me

Fonte: [`grill-me/SKILL.md`](../grill-me/SKILL.md)

O resultado é um **brief**: rascunho descartável da discussão. As decisões finais vão para a spec pela skill [`spec`](spec.md).

```mermaid
flowchart TD
    A([Chamada]) --> M{Quem chamou?}
    M -- "skill spec" --> T1
    M -- usuário --> E{"Existe base?<br/>(ls .claude/brief e docs/spec)"}
    E -- não --> C1
    E -- sim --> I{"Ideia nova ou<br/>usar uma base?<br/>(pula se já dito)"}
    I -- "ideia nova" --> C1
    I -- "usar uma base" --> B1["Listar specs em docs/spec/<br/>e briefs em .claude/brief/<br/>com o estado, ou receber um caminho"]
    B1 --> B2{O que fazer?}
    B2 -- "completar (brief)" --> B3["Perguntar só partes em aberto<br/>atualizar o mesmo brief"]
    B2 -- "aprofundar um assunto" --> T1
    B2 -- "derivar ideia nova" --> B4["Novo brief com outro nome<br/>decisões da spec entram como decididas<br/>perguntar só o que muda"]
    B4 --> CF

    subgraph COMP [Modo completo: amplo, sem esgotar cada parte]
        C1[1. Ideia e tipo] --> C2["2. Núcleo<br/>motivação, objetivo, público, sucesso"]
        C2 --> C3["3. Partes do tipo<br/>1 ou 2 perguntas por parte<br/>(jogo, site, programa, texto, livro, doc, outro)"]
        C3 --> C4["4. Limites<br/>escopo mínimo, fora de escopo,<br/>prioridades, restrições, riscos"]
        C4 --> C5[5. Mostrar o brief<br/>perguntar: falta alguma parte?]
        C5 --> C6{Trouxe algo novo?}
        C6 -- sim --> C3
        C6 -- não --> CF
    end

    subgraph TEMA [Modo tema: profundo, um assunto só]
        T1[Receber o assunto<br/>ler references/tema.md] --> T2["Aprofundar: decisões, regras,<br/>casos, escopo, riscos"]
        T2 --> T3{Assunto grande?}
        T3 -- sim --> T4[Propor dividir<br/>tratar um por vez]
        T4 --> T2
        T3 -- não --> T5{"Resta dúvida que<br/>bloqueia?"}
        T5 -- sim --> T2
        T5 -- não --> TF
    end

    subgraph PERG [Cada pergunta]
        Q1[Uma por vez] --> Q2{Resposta}
        Q2 -- clara --> Q3[Registrar]
        Q2 -- vaga --> Q4[Reformular 1 vez com exemplo]
        Q4 --> Q5{Persistiu?}
        Q5 -- sim --> Q6[Perguntas em aberto]
        Q5 -- não --> Q3
        Q2 -- "não sabe ou depois" --> Q7["Parte fica 'em aberto'<br/>sem insistir"]
        Q2 -- "mudou resposta anterior" --> Q8[Atualizar só o que dependia dela]
    end

    CF["Salvar .claude/brief/ideia.md<br/>(criar no 1º bloco, 1 edição por bloco<br/>de 3 a 5 perguntas)"] --> CR["Resposta: caminho, partes definidas e em aberto<br/>'Para consolidar na spec, use a skill spec'"]
    TF["Salvar brief de tema em<br/>.claude/brief/ideia/tema.md<br/>(não edita a spec)"] --> TQ{Quem chamou?}
    TQ -- spec --> TR[Devolver à spec: caminho e resumo]
    TQ -- usuário --> TU["Dizer o caminho<br/>para levar à spec, use a skill spec"]
    B3 --> CR
    CR --> Z([Fim])
    TR --> Z
    TU --> Z
```

## Notas

- "chega" encerra a qualquer momento; o que faltar vira Suposições ou Perguntas em aberto.
- Não pergunta o que já se sabe (se for provável mas incerto, confirma).
- Livro é texto: cada capítulo é uma parte, e detalhar um capítulo é aprofundar um assunto (formato "Estrutura de capítulo").
- Arquivo já existente: continuar, criar `-2` ou substituir. Nunca sobrescreve em silêncio.
- Nunca edita a spec nem gera tarefas. Não faz commit nem push.
