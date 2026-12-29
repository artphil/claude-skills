---
name: "sync-git"
description: Sincroniza o repositório git local com o remoto, mostrando um panorama antes de commitar, integrar ou enviar. Use quando o usuário pedir sync-git, sincronizar o repositório, atualizar com o remoto, ou subir e baixar as alterações.
---

# sync-git

Deixa a branch atual em dia com o remoto, sem perder trabalho local.

## 1. Panorama (não altera arquivos nem branches)

Rode `git fetch` e `git status -sb`. Se o `fetch` falhar (rede ou permissão), avise e mostre só o estado local. Se houver mais de um remoto, pergunte qual usar. Mostre, de forma curta:

- branch atual e upstream;
- commits à frente e atrás;
- arquivos alterados, em stage e não rastreados.

Se estiver tudo em dia, diga isso e encerre. Se houver merge ou rebase em andamento, HEAD solto ou nenhum remoto, avise e pare.

## 2. Plano

Proponha só os passos necessários e peça um único ok:

1. **Commit**, se houver alterações locais: liste os arquivos e sugira a mensagem, no padrão do `git log` recente. Se também estiver atrás do remoto, pergunte se commita antes ou integra antes (integrar antes evita divergência quando as alterações não tocam os arquivos que chegam).
2. **Integrar**, se estiver atrás: `git pull --ff-only`. Se as branches divergiram, pergunte: rebase ou merge. Recomende rebase quando os commits locais ainda não foram enviados, e merge quando já foram.
3. **Push**, se houver commits a enviar. Sem upstream, proponha `git push -u origin <branch>`. Na branch padrão (`main`, `master`), avise no plano que o push vai direto para ela.

## 3. Execução

- Adicione os arquivos pelo nome, só os aprovados.
- Se o usuário não quiser commitar e as alterações impedirem a integração, pergunte antes de usar stash.
- Em conflito, pare, mostre os trechos e pergunte qual lado prevalece. Nunca resolva sozinho.
- Se o push for recusado, volte ao panorama. Não force.

## 4. Encerramento

Informe em poucas linhas: commits criados, recebidos e enviados, e o que ficou pendente.

## Cuidados

- Sem ok explícito: nada de commit, push, stash ou rebase.
- Nunca use `push --force`, `reset --hard` ou `clean`.
- Avise antes de incluir possíveis segredos (`.env`, chaves, tokens) ou arquivos muito grandes.
- Nunca mencione Claude nem `Co-Authored-By` nos commits.
- Não rode testes nem builds.
