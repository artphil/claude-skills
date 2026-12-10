# Fluxograma: grill-me

Fonte: [`grill-me/SKILL.md`](../grill-me/SKILL.md)

```mermaid
flowchart TD
    A([Chamada]) --> M{Quem chamou?}
    M -- "usuário (modo completo)" --> C1
    M -- "skill spec (modo tema)" --> T1

    subgraph COMP [Modo completo: amplo, sem esgotar cada parte]
        C1[1. Ideia e tipo] --> C2["2. Núcleo<br/>motivação, objetivo, público, sucesso"]
        C2 --> C3["3. Partes do tipo<br/>1 ou 2 perguntas por parte<br/>(jogo, site, programa, texto, doc, outro)"]
        C3 --> C4["4. Limites<br/>escopo mínimo, fora de escopo,<br/>prioridades, restrições, riscos"]
        C4 --> C5[5. Mostrar o brief<br/>perguntar: falta alguma parte?]
        C5 --> C6{Trouxe algo novo?}
        C6 -- sim --> C3
        C6 -- não --> CF
    end

    subgraph TEMA [Modo tema: profundo, um tema só]
        T1[Receber o tema da discussão] --> T2["Aprofundar: decisões, regras,<br/>casos, escopo, riscos"]
        T2 --> T3{Tema grande?}
        T3 -- sim --> T4[Propor dividir<br/>tratar um por vez]
        T4 --> T2
        T3 -- não --> T5{"Resta dúvida que<br/>bloqueia tarefas?"}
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

    CF["Salvar em .claude/brief/slug.md<br/>(criar no 1º bloco, atualizar a cada bloco)"] --> CR["Resposta: caminho, partes definidas e em aberto<br/>'Para virar tarefas, use a skill spec'"]
    TF["Salvar em .claude/brief/slug/tema.md"] --> TR[Devolver à spec: caminho e resumo]
    CR --> Z([Fim])
    TR --> Z
```

## Notas

- "chega" encerra a qualquer momento; o que faltar vira Suposições ou Perguntas em aberto.
- Não pergunta o que já se sabe (se for provável mas incerto, confirma).
- Respostas contraditórias: aponta e pede a decisão.
- Arquivo já existente: continuar, criar `-2` ou substituir. Nunca sobrescreve em silêncio.
- Não gera tarefas, não faz commit nem push.
