# Backlog (spec para tarefas)

Ler só ao gerar ou retomar o backlog de uma parte. Gera as tarefas de **uma parte** do projeto.

## Geração

- Pergunte qual parte (as áreas e seções da spec; recomende a de maior prioridade sem backlog), a menos que o usuário já tenha dito.
- Só gera tarefas de decisões finais da spec. Se a parte tem pergunta em aberto, resolva antes: **simples**, pergunte direto (2 a 5 opções); **complexa**, rode a `grill-me` em modo tema e depois consolide a resposta na spec (com aprovação). Se o usuário adiar, não gere a tarefa que depende disso; ela segue em Pendências.
- Uma parte vira **tarefa** só se tiver: objetivo claro, escopo fechado, "Pronto quando" verificável, nenhuma decisão aberta e tamanho de uma sessão focada. Tarefa grande demais: divida. Fora de escopo nunca vira tarefa; prioridades definem a ordem.
- Salve em `<raiz>/.claude/backlog/<slug>/<parte>/` (fora de repositório, pergunte onde). Numere as tarefas em sequência (001, 002...).
- **Grave o índice e todos os arquivos de tarefa em paralelo**, em uma única mensagem com várias chamadas de escrita.

## Arquivo de tarefa

```markdown
# <Título curto no imperativo>

- **Tipo:** Desenvolver | Escrever
- **Status:** pendente | feita
- **Importância:** baixa | média | alta
- **Modelo sugerido:** Haiku | Sonnet | Opus | n/a
- **Origem:** <caminho do arquivo da spec ou do GDD> > <seção>
- **Depende de:** <números> | nenhuma

## Escopo
<o que entra e o que não entra>

## Pronto quando
- <critério verificável>
```

Pronto quando é verificável sem interpretação. Ex.: "o jogador move o personagem com as setas e colide com paredes"; "texto de ~800 palavras cobrindo A, B e C". Evite "melhorar" e "ficar bom".

Modelo: Haiku para mecânico e de baixo risco, Sonnet para lógica comum, Opus para arquitetura ou parte delicada. `n/a` em Escrever. Importância e modelo alimentam o planejamento da skill `dev`.

## Índice do backlog

```markdown
# <Parte> (<slug>)

**Spec:** <caminho do arquivo da spec ou do GDD>

## Tarefas
| # | Tarefa | Status | Depende de |
|---|--------|--------|------------|
| 001 | <título> | pendente | nenhuma |
```

## Retomada

Se o backlog da parte já existe, pergunte uma vez: "o que mudou ou o que você aprendeu desde a última vez?". Para comparar a spec com a `Origem` das tarefas, não abra os arquivos de tarefa:

```bash
grep -h "Origem" .claude/backlog/<slug>/<parte>/0*.md
```

Seções novas ou alteradas sem tarefa geram tarefas novas. Não altere nem apague as existentes; marque `feita` só quando o usuário disser que terminou.

Quando todas as tarefas estiverem `feita`, ofereça descartar a pasta do backlog (regra de descarte do `SKILL.md`).
