# Fluxograma: sync-git

Fonte: [`sync-git/SKILL.md`](../sync-git/SKILL.md)

```mermaid
flowchart TD
    A([Início]) --> B["Panorama (não altera nada)<br/>git fetch e git status -sb<br/>branch, à frente, atrás, alterações"]
    B --> C{Merge ou rebase em andamento,<br/>HEAD solto ou sem remoto?}
    C -- sim --> C1([Avisar e parar])
    C -- não --> D{Tudo em dia?}
    D -- sim --> D1([Informar e encerrar])
    D -- não --> E["Plano só com os passos necessários<br/>1 commit, 2 integrar, 3 push<br/>pedir UM ok"]
    E --> F{Ok explícito?}
    F -- não --> F1([Nada é feito])
    F -- sim --> G{Alterações locais?}
    G -- sim --> G1[Commit só dos arquivos aprovados<br/>mensagem no padrão do git log<br/>avisar segredos e arquivos grandes]
    G -- não --> H
    G1 --> H{Atrás do remoto?}
    H -- sim --> H1["git pull --ff-only"]
    H1 --> H2{Divergiu?}
    H2 -- sim --> H3[Perguntar: rebase ou merge]
    H2 -- não --> I
    H3 --> I
    H -- não --> I{Commits a enviar?}
    I -- sim --> I1["git push<br/>(sem upstream: push -u origin branch)"]
    I1 --> I2{Recusado?}
    I2 -- sim --> B
    I2 -- não --> Z
    I -- não --> Z
    H1 -. conflito .-> X[Parar, mostrar trechos<br/>perguntar qual lado prevalece]
    Z([Resumo: criados, recebidos,<br/>enviados e pendentes])
```
