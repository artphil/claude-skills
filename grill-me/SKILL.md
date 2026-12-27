---
name: grill-me
description: Interroga o usuário, uma pergunta por vez, para discutir e estruturar uma ideia (jogo, site, programa, texto, documentação) em um brief descartável em .claude/brief/. Pode partir de uma base (brief ou spec) e aprofundar um assunto. Use com "grill me", ideia crua ou para estruturar uma ideia. Não gera spec nem tarefas: para isso existe a skill spec.
---

# grill-me

Discute uma ideia por perguntas sequenciais e registra em um **brief**: rascunho descartável da conversa. O brief não é o documento final. As decisões finais são consolidadas na spec (`docs/spec/`, com o GDD se for jogo) pela skill `spec`, e depois o brief pode ser descartado. Esta skill não cria spec nem tarefas.

## Perguntas

- Uma por vez. Espere a resposta.
- Com respostas plausíveis e finitas: 2 a 5 opções curtas, contando "Outro" quando couber (não em sim/não). A mais provável primeiro. Pergunta aberta: texto livre.
- Com AskUserQuestion, até 4 opções próprias (ela adiciona "Outra"). Sem a ferramenta, opções numeradas no chat, a última "Outro (descreva)".
- Resposta vaga: reformule uma vez com exemplo. Persistindo, vai para Perguntas em aberto.
- Mudou uma resposta: atualize só o que dependia dela.
- Não pergunte o que já se sabe. Se for provável mas incerto, confirme.
- Respostas contraditórias: aponte e peça a decisão.

## Início: ideia nova ou base

Primeiro confira se existe base, sem abrir arquivos: `ls .claude/brief/*.md docs/spec 2>/dev/null`. **Sem base**, vá direto ao modo completo, sem perguntar. **Com base**, pergunte (2 opções mais "Outro"): **ideia nova** ou **usar uma base**, a menos que o usuário já tenha dito (ex: "aprofundar o loop central"). Chamada pela `spec` entra direto no modo tema.

- **Ideia nova:** modo completo, abaixo.
- **Usar uma base:** a base é a **spec** em `docs/spec/<slug>/` ou um brief existente em `.claude/brief/` (só a raiz). Liste as opções com o estado (spec: seções e pendências; brief: partes definidas e em aberto), ou aceite um caminho. Leia o mínimo: da spec, o `index.md` e a seção pedida; do brief, só o que importa (`grep -n "^Estado: em aberto"` para achar as partes em aberto). Depois de escolhida, pergunte o que fazer:
  - **Completar** (brief): pergunte só as partes `em aberto` e as Perguntas em aberto, atualizando o mesmo brief.
  - **Aprofundar um assunto:** modo tema, a partir de uma seção da base.
  - **Derivar uma ideia nova** (ex: sequência ou variante): crie um brief novo, com outro slug. Se a base é a spec, as decisões dela entram como Decisões tomadas e as partes já decididas como `definida`. Confirme com o usuário o que se mantém e pergunte só o que muda.

## Modo completo (ideia nova)

1. Ideia e tipo (jogo, site, programa, texto, documentação ou outro). Livro, conto, roteiro e artigo são **texto**; o livro tem partes próprias (abaixo).
2. Núcleo: motivação, objetivo, público, sucesso.
3. Partes do tipo, com uma ou duas perguntas por parte, só para saber o que ela é e se está definida. Não aprofunde:
   - **Jogo:** gênero e referências, loop central, mecânicas e controles, progressão, economia, conteúdo, UI, arte e áudio, plataforma, monetização, salvamento.
   - **Site:** conversão, jornadas, páginas, conteúdo, funcionalidades, visual, acessibilidade e SEO, stack, integrações.
   - **Programa:** usuários, casos de uso, entradas e saídas, dados, interfaces, integrações, stack, desempenho, segurança, erros e casos limite.
   - **Texto:** formato, premissa ou tese, tom, estrutura e extensão, personagens ou argumentos, fontes, prazo.
   - **Livro** (texto longo): sinopse, gênero e referências, narrador e tom, personagens e arcos, mundo ou cenário, estrutura em capítulos, linha do tempo, extensão e prazo.
   - **Documentação:** leitor, escopo, estrutura, fontes de verdade, exemplos, formato, manutenção.
   - **Outro:** monte as partes com o usuário.
4. Limites: escopo mínimo, fora de escopo, prioridades, restrições, riscos e dependências.
5. Revisão: mostre o brief, pergunte "falta alguma parte?" e confirme.

Parte que o usuário não sabe ou quer deixar para depois fica como "em aberto" e vai para Perguntas em aberto, sem insistir. Encerre quando todas as partes foram tocadas e a revisão não trouxer nada novo, ou com "chega".

## Modo tema (aprofundar um assunto)

Chamado pela `spec` (uma pergunta complexa de uma parte) ou pelo usuário (uma seção do brief ou da spec). Aprofunde só nesse assunto: decisões, regras, casos, escopo e riscos, o bastante para virar decisão final e tarefas bem definidas. Se for grande, proponha dividi-lo e trate um por vez. Encerre quando não restar dúvida que bloqueie, ou com "chega".

Salve sempre um **brief de tema** em `.claude/brief/<slug>/<tema>.md`, no formato de `references/tema.md` (que inclui a "Estrutura de capítulo", para capítulo de livro ou seção de texto). Não edite a spec: ela só muda pela skill `spec`, com aprovação.

- Chamado pela `spec`: devolva o caminho e um resumo curto das decisões e do que continuou em aberto.
- Chamado pelo usuário: diga o caminho e que, para levar as decisões à spec, use a skill `spec`.

## Arquivo

- Em repositório (`git rev-parse --show-toplevel`): `<raiz>/.claude/brief/<slug>.md`; brief de tema em `<raiz>/.claude/brief/<slug>/<tema>.md`. Nomes em kebab-case. Fora de repositório, pergunte onde salvar.
- Crie o arquivo ao fim do primeiro bloco e atualize ao fim de cada bloco, com uma única edição. **Bloco** é um grupo de 3 a 5 perguntas de um mesmo assunto (ex: o núcleo, ou duas ou três partes relacionadas). Assim uma interrupção não perde tudo, sem uma escrita por resposta.
- Se já existir: continuar, criar `-2` ou substituir. Nunca sobrescreva em silêncio.
- Sem commit nem push.

## Formato

Vazio: `nenhuma` ou `n/a`. A `spec` lê o brief por conteúdo, e toda parte termina com `Estado: definida` ou `Estado: em aberto`, para ela saber o que consolidar.

### Brief

```markdown
# <Nome da ideia>

## Resumo
## Tipo
## Motivação
## Objetivo
## Público
## Critérios de sucesso
## Escopo mínimo
## Fora de escopo
## Prioridades
## Restrições
## Riscos e dependências
## Partes
### <parte>
O que é, em 1 a 3 frases.
Estado: definida | em aberto
## Decisões tomadas
- <decisão> (motivo)
## Perguntas em aberto
## Suposições
```

Para o brief de tema e a estrutura de capítulo, leia `references/tema.md` (só no modo tema).

## Resposta final

Modo completo: caminho do brief, quantas partes ficaram definidas e quantas em aberto, e "Para consolidar as decisões na spec e gerar o backlog, use a skill spec.". Modo tema: caminho e resumo curto.
