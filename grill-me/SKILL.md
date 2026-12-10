---
name: grill-me
description: Interroga o usuário, uma pergunta por vez, para transformar uma ideia (jogo, site, programa, texto, documentação) em um brief amplo, que cobre o máximo de partes sem esgotar nenhuma, salvo em .claude/brief/. Também aprofunda um tema pontual a pedido da skill spec, salvando um brief do tema. Use quando o usuário pedir "grill me", trouxer uma ideia crua ou quiser estruturar uma ideia antes de planejar. Não gera tarefas: para isso existe a skill spec.
---

# grill-me

Transforma uma ideia em um brief, por perguntas sequenciais. No modo completo é amplo: cobre o máximo de partes da ideia, sem esgotar nenhuma. A profundidade vem do modo tema, chamado pela `spec`. Não cria tarefas (isso é a skill `spec`).

## Perguntas

- Uma por vez. Espere a resposta.
- Com respostas plausíveis e finitas: 2 a 5 opções curtas, contando "Outro" quando couber (não em sim/não). A mais provável primeiro. Pergunta aberta: texto livre.
- Com AskUserQuestion, até 4 opções próprias (ela adiciona "Outra"). Sem a ferramenta, opções numeradas no chat, a última "Outro (descreva)".
- Resposta vaga: reformule uma vez com exemplo. Persistindo, vai para Perguntas em aberto.
- Mudou uma resposta: atualize só o que dependia dela.
- Não pergunte o que já se sabe. Se for provável mas incerto, confirme.
- Respostas contraditórias: aponte e peça a decisão.

## Modo completo (padrão)

1. Ideia e tipo (jogo, site, programa, texto, documentação ou outro).
2. Núcleo: motivação, objetivo, público, sucesso.
3. Partes do tipo, com uma ou duas perguntas por parte, só para saber o que ela é e se está definida. Não aprofunde:
   - **Jogo:** gênero e referências, loop central, mecânicas e controles, progressão, economia, conteúdo, UI, arte e áudio, plataforma, monetização, salvamento.
   - **Site:** conversão, jornadas, páginas, conteúdo, funcionalidades, visual, acessibilidade e SEO, stack, integrações.
   - **Programa:** usuários, casos de uso, entradas e saídas, dados, interfaces, integrações, stack, desempenho, segurança, erros e casos limite.
   - **Texto:** formato, premissa ou tese, tom, estrutura e extensão, personagens ou argumentos, fontes, prazo.
   - **Documentação:** leitor, escopo, estrutura, fontes de verdade, exemplos, formato, manutenção.
   - **Outro:** monte as partes com o usuário.
4. Limites: escopo mínimo, fora de escopo, prioridades, restrições, riscos e dependências.
5. Revisão: mostre o brief, pergunte "falta alguma parte?" e confirme.

Parte que o usuário não sabe ou quer deixar para depois fica como "em aberto" e vai para Perguntas em aberto, sem insistir. Encerre quando todas as partes foram tocadas e a revisão não trouxer nada novo, ou com "chega".

## Modo tema (chamada pela spec)

Recebe um tema (uma discussão do índice da `spec`). Aprofunde só nele: decisões, regras, casos, escopo e riscos, o bastante para virar tarefas bem definidas. Se o tema for grande, proponha dividi-lo e trate um por vez. Encerre quando não restar dúvida que bloqueie tarefas, ou com "chega".

Salve o brief do tema e devolva à `spec` o caminho e um resumo curto das decisões e do que continuou em aberto.

## Arquivo

- Em repositório (`git rev-parse --show-toplevel`): modo completo em `<raiz>/.claude/brief/<slug>.md`; modo tema em `<raiz>/.claude/brief/<slug>/<tema>.md`. Nomes em kebab-case. Fora de repositório, pergunte onde salvar.
- Crie ao fim do primeiro bloco e atualize a cada bloco, para uma interrupção não perder nada.
- Se já existir: continuar, criar `-2` ou substituir. Nunca sobrescreva em silêncio.
- Sem commit nem push.

## Formato

Os títulos são fixos, pois a skill `spec` os lê. Vazio: `nenhuma` ou `n/a`.

Brief completo:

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
O que é, em 1 a 3 frases. Estado: definida | em aberto
## Decisões tomadas
- <decisão> (motivo)
## Perguntas em aberto
## Suposições
```

Brief de tema:

```markdown
# <Tema> (parte de <slug>)

## Decisões
- <decisão> (motivo)
## Detalhamento
## Escopo
## Riscos e dependências
## Perguntas em aberto
```

## Resposta final

Modo completo: caminho do arquivo, quantas partes ficaram definidas e quantas em aberto, e "Para virar tarefas, use a skill spec.". Modo tema: só o que a `spec` precisa (caminho e resumo).
