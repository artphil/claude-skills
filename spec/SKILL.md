---
name: spec
description: Transforma um brief em tarefas executáveis e em discussões para o que ainda não está definido, salvos em .claude/spec/. Cada tarefa bem definida vira um arquivo com escopo e critérios de aceite; o resto fica como discussão no índice e é resolvido sob demanda, com a skill grill-me quando for complexo. Use quando o usuário pedir spec, planejar, quebrar, destrinchar, organizar um projeto em tarefas ou retomar uma spec. Não use para pedido de código pontual ou tarefa já definida.
---

# spec

Transforma um brief em tarefas e discussões. O objetivo é que tudo vire tarefa: o que está bem definido vira um arquivo de tarefa; o que não está fica como discussão no índice até ser resolvido.

## Estrutura

```
.claude/spec/<slug>/index.md        discussões abertas e lista de tarefas
.claude/spec/<slug>/001-<nome>.md   uma tarefa por arquivo
```

O brief principal fica em `.claude/brief/<slug>.md`; os briefs de tema, em `.claude/brief/<slug>/`.

## Entrada

- **Sempre pergunte qual é a fonte de dados**, uma pergunta (2 a 5 opções, a recomendada primeiro, mais "Outro"), e só siga depois da resposta. Nunca assuma uma fonte, nem quando houver um único brief. Se o usuário já indicou a fonte no pedido (um caminho, ou "só gera"), isso é a resposta: não pergunte de novo.
- **Opções da pergunta:**
  - Os `.md` da raiz de `.claude/brief/` (subpastas são briefs de tema e não entram), cada um com o estado (sem spec; spec com N tarefas e M discussões; com partes novas). Com um único brief, ele é a opção recomendada, mas aguarda a confirmação. Com vários, recomende o que tem partes novas ou ainda não tem spec.
  - Outro documento (GDD, PRD, outline, plano ou qualquer arquivo): o usuário informa o caminho em "Outro".
  - Uma ideia nova: rodar a `grill-me` (modo completo) antes.
  - Só a mensagem: montar o brief a partir do que o usuário escreveu, sem interrogatório.
- O documento pode estar em qualquer formato (brief genérico, GDD, PRD, outline, plano). Leia por **conteúdo**: escopo mínimo ou MVP, fora de escopo, prioridades, restrições e riscos viram o que o brief genérico traria; cada seção de parte com `Estado: definida | em aberto` é uma parte. Na Origem das tarefas, use o nome da seção. Se a seção tiver um link `Detalhes:` para um arquivo de aprofundamento, leia o arquivo também e use o caminho dele na Origem.
- Fonte "ideia nova": rode a `grill-me` (modo completo) pelo Skill tool e use o documento gerado.
- Fonte "só a mensagem" (ou "só gera"): monte o brief a partir da mensagem e registre as lacunas em Suposições.
- Se já existir `.claude/spec/<slug>/index.md`, é uma retomada. Pergunte uma vez: "o que mudou ou o que você aprendeu desde a última vez?", registre a resposta no brief (Decisões tomadas). Depois compare: as Partes e Perguntas em aberto do brief, e os briefs de tema (`.claude/brief/<slug>/`), que não aparecem na Origem de nenhuma tarefa ou discussão, são novos e entram no fluxo. O resto já foi tratado: não duplique.

## Tarefa ou discussão

Uma parte vira **tarefa** só se tiver: objetivo claro, escopo fechado, "Pronto quando" verificável, nenhuma decisão aberta e tamanho de uma sessão focada. Senão, vira **discussão**.

- Partes "definida" do brief geram tarefas. Partes "em aberto" e Perguntas em aberto geram discussões.
- Fora de escopo nunca vira tarefa. Prioridades definem a ordem.
- Riscos e dependências viram `Depende de` nas tarefas e `bloqueia` nas discussões.
- Tarefa grande demais: divida.

## Discussões

Cada uma no índice, com a pergunta-chave e as tarefas que ela bloqueia (ou "nenhuma"). Depois de gerar o índice, ofereça resolver a que mais bloqueia; o usuário escolhe qual e quando.

- **Simples** (resposta curta): pergunte direto, com 2 a 5 opções, incluindo "Outro" quando couber. A resposta entra no escopo das tarefas resultantes.
- **Complexa:** rode a `grill-me` em modo tema pelo Skill tool. Ela salva o brief do tema e devolve o caminho e o resumo. Gere as tarefas a partir dele (campo Origem).
- **Apague a discussão do índice só depois de o resultado estar salvo** (em tarefa ou em brief de tema). Se sobrou algo em aberto, troque pela pergunta restante.

## Arquivo de tarefa

```markdown
# <Título curto no imperativo>

- **Tipo:** Desenvolver | Escrever
- **Status:** pendente | feita
- **Importância:** baixa | média | alta
- **Modelo sugerido:** Haiku | Sonnet | Opus | n/a
- **Origem:** <brief> > <parte ou pergunta>, ou o caminho do brief de tema
- **Depende de:** <números> | nenhuma

## Escopo
<o que entra e o que não entra>

## Pronto quando
- <critério verificável>
```

Pronto quando é verificável sem interpretação. Ex.: "o jogador move o personagem com as setas e colide com paredes"; "texto de ~800 palavras cobrindo A, B e C". Evite "melhorar" e "ficar bom".

Modelo: Haiku para mecânico e de baixo risco, Sonnet para lógica comum, Opus para arquitetura ou parte delicada. `n/a` em Escrever. Importância e modelo alimentam o planejamento da skill `dev`.

## Índice

```markdown
# <Nome da ideia>

**Brief:** .claude/brief/<slug>.md

## Discussões
- <pergunta-chave> (origem: <brief> > <parte>; bloqueia: 003, 004)

## Tarefas
| # | Tarefa | Status | Depende de |
|---|--------|--------|------------|
| 001 | <título> | pendente | nenhuma |
```

## Salvar

- Em repositório (`git rev-parse --show-toplevel`): `<raiz>/.claude/spec/<slug>/`. Fora dele, pergunte onde salvar.
- Numere as tarefas em sequência (001, 002...). Em retomada, só acrescente tarefas novas: não altere nem apague as existentes, e marque `feita` apenas quando o usuário disser que terminou.
- Sem commit nem push.

## Resposta final

Curta: caminho do índice, tarefas criadas e discussões abertas. Não repita o conteúdo no chat.
