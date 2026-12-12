# Fluxograma: grill-me

Fonte: [`grill-me/SKILL.md`](../grill-me/SKILL.md)

```mermaid
flowchart TD
    A([Chamada]) --> M{Quem chamou?}
    M -- "skill spec" --> T1
    M -- usuário --> I{"Ideia nova ou<br/>usar uma base?<br/>(pula se já dito)"}
    I -- "ideia nova" --> C1
    I -- "usar uma base" --> B1["Listar documentos de .claude/brief/<br/>com o estado, ou receber um caminho"]
    B1 --> B2{O que fazer?}
    B2 -- completar --> B3["Perguntar só partes em aberto<br/>atualizar o mesmo arquivo"]
    B2 -- "aprofundar um assunto" --> T1
    B2 -- "derivar ideia nova" --> B4["Copiar a base com outro slug<br/>confirmar o que se mantém<br/>perguntar só o que muda"]
    B4 --> CF1

    subgraph COMP [Modo completo: amplo, sem esgotar cada parte]
        C1[1. Ideia e tipo] --> CF1["2. Formato: sugerir o melhor para o tipo<br/>GDD (jogo), PRD (site, programa),<br/>outline (texto), plano (doc)<br/>ou brief genérico"]
        CF1 --> CF2["Local: sugerir .claude/brief/slug.md<br/>perguntar se quer mudar"]
        CF2 --> C2["3. Núcleo<br/>motivação, objetivo, público, sucesso"]
        C2 --> C3["4. Partes do tipo<br/>1 ou 2 perguntas por parte<br/>(cada parte vira uma seção do formato)"]
        C3 --> C4["5. Limites<br/>escopo mínimo, fora de escopo,<br/>prioridades, restrições, riscos"]
        C4 --> C5[6. Mostrar o documento<br/>perguntar: falta alguma parte?]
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
        T5 -- não --> TQ{Quem chamou?}
        TQ -- spec --> TF
        TQ -- usuário --> TU{Destino}
        TU -- "atualizar a seção" --> TU1[Ampliar a seção no documento original]
        TU -- "extrair e ampliar" --> TU2["Novo arquivo do tema<br/>seção original vira resumo e link"]
        TU -- "novo documento" --> TU3[Arquivo independente<br/>original não muda]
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

    CF["Salvar no local escolhido<br/>(padrão .claude/brief/slug.md)<br/>criar no 1º bloco, atualizar a cada bloco"] --> CR["Resposta: caminho, formato, partes definidas e em aberto<br/>'Para virar tarefas, use a skill spec'"]
    TF["Salvar em .claude/brief/slug/tema.md"] --> TR[Devolver à spec: caminho e resumo]
    TU1 --> UR[Dizer o que mudou<br/>sugerir spec se quiser tarefas]
    TU2 --> UR
    TU3 --> UR
    B3 --> UR2[Resposta: o que foi completado]
    CR --> Z([Fim])
    TR --> Z
    UR --> Z
    UR2 --> Z
```

## Notas

- "chega" encerra a qualquer momento; o que faltar vira Suposições ou Perguntas em aberto.
- Não pergunta o que já se sabe (se for provável mas incerto, confirma).
- Respostas contraditórias: aponta e pede a decisão.
- Arquivo já existente: continuar, criar `-2` ou substituir. Nunca sobrescreve em silêncio.
- Toda parte termina com `Estado: definida` ou `Estado: em aberto`, em qualquer formato, para a `spec` ler por conteúdo.
- Livro é texto: cada capítulo é uma parte do outline, e detalhar um capítulo é aprofundar um assunto (formato "Estrutura de capítulo").
- Brief de tema fica em `.claude/brief/<slug>/` (padrão); chamado pelo usuário, ele pode mudar o local.
- Não gera tarefas, não faz commit nem push.
