---
name: dev
description: Use para implementar tarefas do backlog, desenvolver uma tarefa ou corrigir um bug em código (JS/React/Vue, GDScript/Godot, Python). Testes primeiro, pergunta contexto se faltar, trabalhos grandes viram microtasks delegadas por modelo e validadas, com relatório curto.
---

# Dev

Desenvolvimento em JavaScript, GDScript (Godot) e Python. Esta skill é autônoma: não depende de CLAUDE.md.

## 1. Contexto

Verificar se existe backlog em `.claude/backlog/<slug>/<parte>/index.md` (gerado pela skill `spec`). **Ler só o índice**: a tabela já tem Status e Depende de. Oferecer as tarefas **prontas** (`pendente`, com todas as dependências `feita`) e abrir **só os arquivos das tarefas escolhidas**. Cada tarefa tem escopo e `Pronto quando` (os critérios de aceite), importância e modelo sugerido (`n/a` é ignorado), que alimentam o planejamento. Várias tarefas prontas podem ser feitas juntas. Cada tarefa aponta para a spec (`Origem`): ler **só a seção indicada**, sem abrir o arquivo inteiro (ex: `awk '/^## Seção/{f=1;next} /^## /{f=0} f' arquivo.md`). Decisão em aberto nas Pendências da spec não é tarefa: se bloquear o que quero fazer, avisar e sugerir a skill `spec`. Ao terminar, perguntar se marco a tarefa como `feita`, atualizando o arquivo da tarefa **e** a linha do índice na mesma mensagem, para não divergirem; com todas `feita`, sugerir descartar o backlog daquela parte (só apagar com o meu ok). Sem contexto (projeto, objetivo, tarefas ou arquivos), perguntar antes de tudo, de forma curta. Com backlog, seguir.

## 2. Modo de execução

Perguntar uma vez, a menos que eu já tenha dito. Se também faltar contexto (passo 1), fazer as duas perguntas **em uma única chamada** (AskUserQuestion aceita até 4):

> Testes e demais comandos de desenvolvimento (build, lint, check) rodam em modo **automático** ou **parando para perguntar**?

- **Automático:** roda testes, lint em modo check e builds locais, e reporta o resultado.
- **Perguntando (padrão sem resposta):** não roda nada; sugere o comando e aguarda.

Vale para a conversa toda e é repassado aos agentes. Em qualquer modo, nunca rodar sem pedido explícito: deploy, `git commit`, `git push`, `npm install`, instalar pacotes, `--fix` automático.

## 3. Tamanho do trabalho

- **Pequena** (estimativa de até 6 arquivos alterados): fazer direto, sem agentes, seguindo testes primeiro (passo 4) e as regras de execução (passo 5). No fim, entregar o relatório (passo 6) e sugerir `/diff-review` em **sessão nova**, pois revisar na mesma sessão que implementou não é revisão independente.
- **Grande ou ambígua** (mais de 6 arquivos, ou requisitos incertos): ler `references/fluxo-agentes.md` e seguir o fluxo com agentes (planejamento, execução, validação e revisão final). Depois, relatório (passo 6).

## 4. Testes primeiro

Em toda tarefa, microtask e na tarefa global, quando couber teste, **o teste vem antes da implementação**:

1. Escrever o teste a partir dos critérios de aceite.
2. Modo automático: rodar e confirmar que falha pelo motivo certo. Modo perguntando: indicar comando e resultado esperado.
3. Implementar até passar.

Se não couber teste (visual, texto, config, cena de Godot), registrar o motivo e usar checklist de validação manual.

**Correção de bug: vermelho primeiro.** Antes de corrigir, escrever o teste que reproduz o bug e fazê-lo falhar contra o código atual, pelo motivo do bug. Guardar a **mensagem de falha** para o relatório. No modo perguntando, indicar o comando e a falha esperada, e aguardar eu colar o resultado.

Regras de teste:
- **Nunca afrouxar uma asserção, tolerância ou valor esperado para o teste passar** (ex: trocar igualdade exata por `>`). Se o código não bate com o esperado, relatar a divergência.
- Antes de criar um teste, procurar um parecido para evoluir ou parametrizar.
- Evitar duplicação: helpers, fixtures, `pytest.mark.parametrize`, `test.each`.
- Teste caro em performance ou memória: avaliar custo-benefício e perguntar antes, em qualquer modo.

## 5. Regras de execução

Valem para o fluxo direto e para cada executor:

- **Escopo fechado:** entregar só o que a tarefa ou a spec pede. Funcionalidade a mais vira decisão na spec e tarefa no backlog, não brinde.
- **Parar na divergência:** se a spec contradiz o código, muda o objetivo, ou deixa um comportamento em aberto, parar. Levar a divergência a mim e só retomar com a minha decisão. No fluxo com agentes, o executor devolve ao coordenador, que leva a mim. Nunca decidir sozinho. Comportamento combinado vira caso de teste antes do código. **A spec é viva:** depois da minha decisão, propor a atualização da seção afetada em `docs/spec/` (e do `gdd.md`, se for decisão de design), mostrar o trecho e gravar só com a minha aprovação, para a spec não envelhecer.
- **Nomes em inglês:** variáveis, constantes, funções e métodos, classes, nodes, arquivos e pastas de código criados (inclusive os de teste e os nomes dos casos de teste) ficam em inglês, seguindo a convenção da stack. Em projeto existente com outro padrão, confirmar antes de divergir.
- **Abstração tardia:** prefira três linhas parecidas a uma abstração precipitada. Só extrair helper quando o terceiro caso mostrar a forma.

## 6. Relatório final

Só quando tudo terminar, no fluxo direto e no com agentes. Curto:

- Tabela de critérios: uma linha por critério de aceite, com `Critério | Verificação que o fixa (teste ou artefato) | Resultado`. Critério sem verificação verde entra como **não atendido**; no modo perguntando, como **não verificado** até eu colar o resultado.
- Fluxo com agentes: uma linha por microtask (modelo, ciclos) e o resultado da revisão final, por criticidade.
- Testes criados e o que ficou sem teste (com motivo).
- Em correção de bug: a **mensagem de falha** da execução vermelha, citada.
- Arquivos alterados e pendências que dependem de mim.
- O comando para validar (`npm test`, `godot --check-only`, `pytest -x`) ou seu resultado se rodou no modo automático.

## Regras gerais

Se houver CLAUDE.md ou instruções globais que conflitem com estas regras, vale o que eu escolhi nesta conversa (por exemplo, o modo de execução do passo 2).

- Nada de `git commit` ou `git push` sem eu pedir. Eu reviso o diff.
- Mesmo com commit permitido, nunca mencionar Claude, `Co-Authored-By` ou atribuição parecida no título ou na descrição.
- Pode editar arquivos, rodar linters em modo check (sem `--fix` salvo pedido) e sugerir comandos.
- Respostas diretas, sem preâmbulo; explicar só o que não for óbvio.
- Mostrar diff ou trecho, não o arquivo inteiro.
- Sem travessão (usar vírgula, ponto ou parênteses). Linguagem natural, sem formalismo.

## Stacks (ler só a que se aplica)

- JavaScript: `references/js.md`
- GDScript/Godot: `references/godot.md`
- Python: `references/python.md`
