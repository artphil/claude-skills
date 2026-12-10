# Fluxograma: sync-notion

Fonte: [`sync-notion/SKILL.md`](../sync-notion/SKILL.md)

```mermaid
flowchart TD
    A([Início]) --> N{Conector do Notion<br/>disponível?}
    N -- não --> N1([Avisar e parar])
    N -- sim --> B{Existe<br/>.claude/sync-notion.md?}
    B -- não --> B1[Criar e perguntar para preencher<br/>aguardar confirmação]
    B -- sim --> C
    B1 --> C

    C["Panorama (somente leitura)<br/>pré-filtro por data de edição<br/>hashes via sha256sum<br/>árvore até a profundidade configurada"] --> D[Mostrar tabela com OK ou Analisar<br/>uma única vez]
    D --> D1["Imprimir: Você pode adicionar<br/>ou remover arquivos da lista."]
    D1 --> E{Algum Analisar?}
    E -- não --> E1[Perguntar se quer adicionar arquivo]
    E1 -- não --> END1([Tudo em dia])
    E1 -- sim --> ADJ
    E -- sim --> E2[Perguntar se pode começar]
    E2 --> ADJ{Ajustes na lista?}
    ADJ -- "remover" --> R1["Mover página para Ignoradas<br/>(nada é apagado)"]
    ADJ -- "adicionar" --> R2[Perguntar página e modo<br/>incluir na tabela]
    ADJ -- "só começar" --> F
    R1 --> F
    R2 --> F

    F[Para cada item Analisar, em sequência] --> G{Situação}
    G -- "arquivo ausente" --> G1[Perguntar: remover mapeamento<br/>ou recriar a partir do Notion]
    G -- "sem página no Notion" --> G2[Incrementar tag, criar página]
    G -- "página nova no Notion" --> G3["Seção 6: sincronizar<br/>ou ignorar"]
    G -- "os dois existem" --> H{O que difere?}
    H -- "só o projeto" --> H1[Incrementar tag e propagar ao Notion]
    H -- "só o Notion" --> H2["Perguntar por trecho:<br/>descartar ou atualizar o projeto<br/>(prévia antes de gravar)"]
    H -- "os dois" --> H3[Mostrar diferenças<br/>perguntar qual prevalece]
    H -- "conteúdo idêntico" --> H4[Só atualizar hashes]
    G1 --> K
    G2 --> K
    G3 --> K
    H1 --> K
    H2 --> K
    H3 --> K
    H4 --> K
    K["Aplicar só o que mudou (notion-update-page)<br/>reler o Notion, gravar hashes e data"] --> M{Mais itens?}
    M -- sim --> F
    M -- não --> Z["Resumo: criados, alterados,<br/>analisados sem alteração"]
    Z --> Y([Fim])
```

## Notas

- Nunca apaga página do Notion nem arquivo do projeto.
- Se a escrita no Notion falhar no meio de uma página, não grava os hashes dela e avisa.
- Não executa testes, builds nem commits.
