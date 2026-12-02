---
name: spec
description: Transforma uma ideia em uma lista de tarefas pequenas e mensuráveis, salva como spec em .claude/spec/. Usa o brief da skill grill-me ou, se não houver, roda a grill-me antes. Use quando o usuário pedir spec, planejar, quebrar, destrinchar ou organizar um projeto em tarefas. Não use para pedido de código pontual ou tarefa já definida.
---

# spec

Converte um brief em uma lista de tarefas aplicáveis, no formato que a skill `dev` lê. Não reabre o interrogatório.

## Entrada

- Brief indicado pelo usuário, ou o único existente em `.claude/brief/`. Se houver vários, pergunte qual.
- Sem brief: rode a skill `grill-me` pelo Skill tool e use o brief gerado.
- Se o usuário disser "só gera": monte o brief a partir da mensagem e registre as lacunas em Suposições.
- Perguntas permitidas (uma por vez, no máximo 2 opções mais "Outra"): qual brief usar, dividir em specs, onde salvar, o que fazer com arquivo existente.

## Do brief para as tarefas

- Escopo mínimo gera as tarefas.
- Fora de escopo nunca vira tarefa.
- Prioridades definem a ordem; as primeiras tarefas destravam as seguintes.
- Decisões adiadas viram tarefas do tipo Discutir.
- Cada tarefa é claramente menor que a ideia e cabe em uma sessão focada. Se exige "primeiro decidir X, depois fazer Y", são duas tarefas.
- Alvo: 5 a 12 tarefas (1 a 3 se a ideia for pequena). Se passar de 12, pergunte se divide em specs por fase.
- Dependências só quando existirem de fato.

## Tipos de tarefa

- **Desenvolver**: produzir algo que funciona (código, mecânica, tela, script, protótipo).
- **Escrever**: produzir texto (capítulo, seção de documentação, roteiro).
- **Discutir**: resolver uma dúvida ou escolha. A saída é uma decisão ou novas tarefas.

## Critério de pronto mensurável

Verificável por qualquer pessoa, sem interpretação:

- Desenvolver: "o jogador move o personagem com as setas e colide com paredes".
- Escrever: "texto de ~800 palavras cobrindo A, B e C".
- Discutir: "decisão registrada entre A e B, com motivo em 2 frases".

Evite "melhorar", "ficar bom", "entender melhor".

## Onde salvar

1. Em repositório (`git rev-parse --show-toplevel`): `<raiz>/.claude/spec/<slug>.md`, com o mesmo slug do brief.
2. Fora de repositório, pergunte onde salvar.
3. Se já existir, pergunte: criar `<slug>-2` ou substituir.
4. Não faça commit nem push.

## Formato

```markdown
# <Nome da ideia>

**Objetivo:** <uma frase>
**Tipo:** <jogo | site | programa | texto | documentação>
**Brief:** .claude/brief/<slug>.md

## Suposições
- <herdadas do brief ou assumidas aqui>

## Tarefas

### 1. <Título curto no imperativo>
- **Tipo:** Desenvolver | Escrever | Discutir
- **Importância:** baixa | média | alta
- **Modelo sugerido:** Haiku | Sonnet | Opus | n/a
- **Pronto quando:** <critério verificável>
- **Depende de:** <números> | nenhuma
- **Gera:** <o que a decisão produz> (só em Discutir)
```

Modelo: Haiku para mecânico e de baixo risco, Sonnet para lógica comum, Opus para arquitetura ou parte delicada. Use `n/a` em Escrever e Discutir. Importância e modelo alimentam o planejamento da skill `dev`.

## Resposta final

Curta: caminho do arquivo, quantidade de tarefas e, se houver, a tarefa Discutir mais importante para começar. Não repita o conteúdo no chat.
