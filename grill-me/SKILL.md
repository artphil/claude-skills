---
name: grill-me
description: Interroga o usuário, uma pergunta por vez, para estruturar e formalizar uma ideia ampla (jogo, site, programa, texto, documentação) em um brief salvo em .claude/brief/. Use quando o usuário pedir "grill me", trouxer uma ideia crua ou quiser clarear o escopo antes de planejar. Não gera tarefas: para isso existe a skill spec.
---

# grill-me

Transforma uma ideia crua em um brief formal. Só interroga e registra. Não cria tarefas (isso é a skill `spec`).

## Como fazer perguntas

Vale para qualquer pergunta desta skill, inclusive a de onde salvar.

- Uma pergunta por vez. Espere a resposta antes da próxima, porque ela costuma mudar ou eliminar a seguinte.
- No máximo 2 opções curtas e distintas, mais "Outra". Com mais de duas saídas plausíveis, escolha as 2 mais prováveis e deixe o resto para "Outra".
- Pergunta aberta: aceite texto livre, sem opções.
- Com a ferramenta AskUserQuestion, ela já adiciona "Outra", então não crie uma manual. Sem a ferramenta, escreva no chat com opções numeradas e termine com `3. Outra (descreva)`.
- Resposta vaga: reformule uma vez com um exemplo. Se continuar vaga, registre em Suposições e siga.
- Se o usuário mudar uma resposta anterior, atualize e siga, sem reabrir o resto.
- Não pergunte o que dá para deduzir do contexto ou do projeto.

## Critério de parada

Pare quando estes campos estiverem preenchidos: objetivo, tipo, escopo mínimo, fora de escopo e prioridade. Público e restrições só entram se mudarem o escopo.

O usuário pode encerrar antes ("chega", "pode gerar"). Nesse caso, assuma o mais razoável e liste em Suposições.

Só vira Decisão adiada o que o usuário adiar de propósito ("decidir depois"). Dúvida que ele pode responder agora é perguntada.

## Onde salvar

1. Verifique se está em um repositório: `git rev-parse --show-toplevel`.
2. Se estiver, salve em `<raiz>/.claude/brief/<slug>.md`, criando a pasta se preciso. Slug curto, minúsculo, com hífens (ex: `jogo-idle-pesca`).
3. Fora de repositório, pergunte onde salvar (pasta atual ou home, mais "Outra"). Não escolha por conta própria.
4. Se já existir, pergunte: criar `<slug>-2` ou substituir. Não sobrescreva em silêncio.
5. Não faça commit nem push.

## Formato do brief

Todos os campos sempre, com `nenhuma` ou `n/a` quando vazios.

```markdown
# <Nome da ideia>

## Resumo
<2 a 3 frases>

## Tipo
<jogo | site | programa | texto | documentação>

## Objetivo
<uma frase>

## Público

## Escopo mínimo
- <o que precisa existir para a ideia valer>

## Fora de escopo
- <o que ficou de fora de propósito>

## Prioridades
1. <ordem do que importa mais>

## Restrições

## Suposições
- <o que foi assumido sem confirmação>

## Decisões adiadas
- <o que o usuário quis decidir depois>
```

## Resposta final

Curta: caminho do arquivo e uma linha de resumo. Termine com: "Para virar tarefas, use a skill spec."
