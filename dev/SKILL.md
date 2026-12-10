---
name: dev
description: Use para desenvolvimento de código (JS/React/Vue, GDScript/Godot, Python). Testes primeiro, pergunta contexto se faltar, specs grandes viram microtasks delegadas por modelo e validadas, com relatório curto.
---

# Dev

Desenvolvimento em JavaScript, GDScript (Godot) e Python. Esta skill é autônoma: não depende de CLAUDE.md.

## 1. Contexto

Verificar se existe spec em `.claude/spec/*.md` (gerada pela skill `grill-me`) e, se houver, oferecer usá-la (listar os nomes). A spec traz importância e modelo sugerido por tarefa, que alimentam o planejamento. Sem contexto (projeto, objetivo, spec ou arquivos), perguntar antes de tudo, de forma curta. Com spec, seguir.

## 2. Modo de execução

Perguntar uma vez, a menos que eu já tenha dito:

> Testes e demais comandos de desenvolvimento (build, lint, check) rodam em modo **automático** ou **parando para perguntar**?

- **Automático:** roda testes, lint em modo check e builds locais, e reporta o resultado.
- **Perguntando (padrão sem resposta):** não roda nada; sugere o comando e aguarda.

Vale para a conversa toda e é repassado aos agentes. Em qualquer modo, nunca rodar sem pedido explícito: deploy, `git commit`, `git push`, `npm install`, instalar pacotes, `--fix` automático.

## 3. Tamanho da spec

- **Pequena** (estimativa de até 3 arquivos alterados): fazer direto, sem agentes, seguindo testes primeiro (passo 5) e as regras de escopo e divergência (passo 6). No fim, sugerir `/code-review` em sessão nova (passo 8).
- **Grande ou ambígua** (mais de 3 arquivos, ou requisitos incertos): fluxo com agentes (passos 4 a 9).

## 4. Planejamento

Agente **Opus** (effort medium; **high** se a spec for muito grande, ambígua ou arquitetural). Ler só o código relevante e devolver um plano **compacto** (tabela ou lista curta, sem prosa) com:

- **Decisões do dono:** lista das decisões que dependem de mim, cada uma com a recomendação do planejador. A execução **só começa depois da minha resposta**. O que virar texto de spec vai para `pending.md` (ao lado da spec), sem editar a spec.
- **Microtasks** que:
  - sejam agrupadas quando triviais e relacionadas (ex: renomear + ajustar imports), evitando microtasks minúsculas;
  - tenham: título, arquivos, dependências, critérios de aceite verificáveis, testes a escrever primeiro (ou motivo de não caber), importância (baixa, média, alta) e modelo recomendado.

Também definir os testes da tarefa global (integração) quando couberem.

Modelo:
- **Haiku:** mecânico e de baixo risco (boilerplate, renomear, texto, config simples).
- **Sonnet:** lógica comum, features e refactors médios. Também onde o teste mistura cálculo de float ou paridade com outro sistema, mesmo que o resto seja simples.
- **Opus:** arquitetura, lógica delicada, segurança, concorrência, performance, ou tarefa da qual outras dependem.

Na dúvida, subir um nível se a importância for alta.

**Arquivo de estado:** no fluxo com agentes, o coordenador mantém `.claude/dev-estado.md` com o plano, o estado de cada microtask (ciclo, aprovada, pendência) e as decisões do dono. Atualizar a cada mudança de estado. Retomar depois de uma interrupção é ler esse arquivo. Não commitar (avisar para ignorá-lo no git).

## 5. Testes primeiro

Em toda microtask e na tarefa global, quando couber teste, **o teste vem antes da implementação**:

1. Escrever o teste a partir dos critérios de aceite.
2. Modo automático: rodar e confirmar que falha pelo motivo certo. Modo perguntando: indicar comando e resultado esperado.
3. Implementar até passar.

O planejador define os testes globais no plano. Um agente os escreve antes das microtasks (no modelo recomendado no plano), e eles são rodados no fim. Se não couber teste (visual, texto, config, cena de Godot), registrar o motivo e usar checklist de validação manual.

**Correção de bug: vermelho primeiro.** Antes de corrigir, escrever o teste que reproduz o bug e fazê-lo falhar contra o código atual, pelo motivo do bug. Guardar a **mensagem de falha** para o relatório. No modo perguntando, indicar o comando e a falha esperada, e aguardar eu colar o resultado.

Regras de teste:
- **Nunca afrouxar uma asserção, tolerância ou valor esperado para o teste passar** (ex: trocar igualdade exata por `>`). Se o código não bate com o esperado, relatar a divergência.
- Antes de criar um teste, procurar um parecido para evoluir ou parametrizar.
- Evitar duplicação: helpers, fixtures, `pytest.mark.parametrize`, `test.each`.
- Teste caro em performance ou memória: avaliar custo-benefício e perguntar antes, em qualquer modo.

## 6. Execução

- Um agente por microtask, no modelo do plano, em paralelo quando não houver dependência.
- Paralelo só com **conjuntos de arquivos disjuntos** (incluindo arquivos de teste). O plano deve garantir isso; se duas microtasks tocam o mesmo arquivo, rodar em sequência.
- Cada agente recebe **só**: a microtask, os critérios, os testes a escrever, os arquivos relevantes, o modo de execução, as regras gerais abaixo e o arquivo de referência da stack dele.
- **O executor roda só o teste da sua microtask** (ex: o script dele no GUT, um arquivo no pytest). A suíte completa é rodada apenas pelo coordenador, ao fim de cada onda de microtasks. Executores paralelos rodando a suíte inteira geram colisão e falhas que são de outro agente.
- Cada executor devolve, além do diff, um relato curto de testes: o que escreveu, o resultado antes de implementar (falhou por qual motivo) e o resultado final. No modo perguntando, o comando e o resultado esperado. Em correções, informar **trecho e número de linha de cada ponto corrigido**; "feito" sem isso não vale.
- Guardar o ID de cada executor: ele mesmo faz as correções. Sem `SendMessage` disponível, abrir um novo agente do mesmo modelo com o feedback e o diff anexados.
- **Escalar o modelo:** se o executor reprova no 1º ciclo por problema de qualidade de teste, o 2º ciclo vai para um agente do modelo acima (com o feedback e o diff anexados).

Regras que valem para o fluxo direto e para cada executor:
- **Escopo fechado:** entregar só o que a microtask ou a spec pede. Funcionalidade a mais vira spec própria, não brinde.
- **Parar na divergência:** se a spec contradiz o código, muda o objetivo, ou deixa um comportamento em aberto, parar. O executor devolve a divergência ao coordenador, que leva a mim, e só retoma com a minha decisão. Nunca decidir sozinho. Comportamento combinado vira caso de teste antes do código.
- **Abstração tardia:** prefira três linhas parecidas a uma abstração precipitada. Só extrair helper quando o terceiro caso mostrar a forma.

## 7. Validação

Por importância:
- **Alta:** um Opus revisa a microtask sozinho, **com acesso ao repositório**. No modo automático, ele roda o código e os testes em uma **cópia descartável** (scratchpad, nunca no repositório), inclusive mutantes para ver se os testes falham quando deveriam. No modo perguntando, lista os comandos que rodaria.
- **Média:** um Opus revisa em lote, várias microtasks de uma vez, só com o diff.
- **Baixa:** sem revisão por LLM. Se os testes passam e o diff bate com os critérios, aprova.

Sem acesso ao repositório (média), o revisor recebe só o **diff, os critérios, os testes e o relato de testes do executor**. Confere critérios, regras desta skill, se os testes existem e se o relato mostra que falharam antes de implementar (a ordem não aparece no diff, então vale o relato).

**A 1ª revisão devolve a lista completa**, separada em:
- **Bloqueia:** comportamento errado ou cobertura insuficiente. Só isso reprova e gera ciclo.
- **Estilo:** nomes, mensagens, linhas em branco etc. Não gera ciclo; o executor resolve tudo de uma vez ao final, sem nova revisão.

Reprovado: enviar os itens que bloqueiam ao **mesmo executor** (SendMessage) e revalidar. As revisões seguintes verificam **só os itens abertos e regressões**, sem procurar problemas novos. Máximo **2 ciclos**; depois disso, registrar como pendência e seguir, pois o problema costuma estar no plano ou na spec.

## 8. Revisão final independente

Com todas as microtasks aprovadas, despachar um subagente **Opus com contexto limpo** para revisar o conjunto. O prompt traz **só o alvo**: o diff total e a spec (ou os critérios). **Não repassar** o que foi concluído, tentado, descartado ou dado como resolvido, para o revisor não herdar a intenção da implementação.

Agrupar o resultado por criticidade. Para cada problema: resumo curto e a melhor correção sugerida. Problemas reais voltam ao executor da microtask correspondente (dentro do limite de ciclos).

Rodar a revisão na mesma sessão que implementou não conta como revisão independente e não deve ser reportado como tal. No fluxo direto (spec pequena), sugerir `/code-review` em **sessão nova**.

## 9. Relatório final

Só quando tudo terminar. Curto:

- Tabela de critérios: uma linha por critério de aceite, com `Critério | Verificação que o fixa (teste ou artefato) | Resultado`. Critério sem verificação verde entra como **não atendido**.
- Uma linha por microtask (modelo, ciclos).
- Testes criados e o que ficou sem teste (com motivo).
- Em correção de bug: a **mensagem de falha** da execução vermelha, citada.
- Resultado da revisão final, por criticidade.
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
