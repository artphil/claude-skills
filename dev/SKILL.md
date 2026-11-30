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

- **Pequena** (estimativa de até 3 arquivos alterados): fazer direto, sem agentes, seguindo testes primeiro (passo 5).
- **Grande ou ambígua** (mais de 3 arquivos, ou requisitos incertos): fluxo com agentes (passos 4 a 8).

## 4. Planejamento

Agente **Opus** (effort medium; **high** se a spec for muito grande, ambígua ou arquitetural). Ler só o código relevante e devolver um plano **compacto** (tabela ou lista curta, sem prosa) com microtasks que:

- sejam agrupadas quando triviais e relacionadas (ex: renomear + ajustar imports), evitando microtasks minúsculas;
- tenham: título, arquivos, dependências, critérios de aceite verificáveis, testes a escrever primeiro (ou motivo de não caber), importância (baixa, média, alta) e modelo recomendado.

Também definir os testes da tarefa global (integração) quando couberem.

Modelo:
- **Haiku:** mecânico e de baixo risco (boilerplate, renomear, texto, config simples).
- **Sonnet:** lógica comum, features e refactors médios.
- **Opus:** arquitetura, lógica delicada, segurança, concorrência, performance, ou tarefa da qual outras dependem.

Na dúvida, subir um nível se a importância for alta.

## 5. Testes primeiro

Em toda microtask e na tarefa global, quando couber teste, **o teste vem antes da implementação**:

1. Escrever o teste a partir dos critérios de aceite.
2. Modo automático: rodar e confirmar que falha pelo motivo certo. Modo perguntando: indicar comando e resultado esperado.
3. Implementar até passar.

O planejador define os testes globais no plano. Um agente os escreve antes das microtasks (no modelo recomendado no plano), e eles são rodados no fim. Se não couber teste (visual, texto, config, cena de Godot), registrar o motivo e usar checklist de validação manual.

Regras de teste:
- Antes de criar um teste, procurar um parecido para evoluir ou parametrizar.
- Evitar duplicação: helpers, fixtures, `pytest.mark.parametrize`, `test.each`.
- Teste caro em performance ou memória: avaliar custo-benefício e perguntar antes, em qualquer modo.

## 6. Execução

- Um agente por microtask, no modelo do plano, em paralelo quando não houver dependência.
- Paralelo só com **conjuntos de arquivos disjuntos** (incluindo arquivos de teste). O plano deve garantir isso; se duas microtasks tocam o mesmo arquivo, rodar em sequência.
- Cada agente recebe **só**: a microtask, os critérios, os testes a escrever, os arquivos relevantes, o modo de execução, as regras gerais abaixo e o arquivo de referência da stack dele.
- Cada executor devolve, além do diff, um relato curto de testes: o que escreveu, o resultado antes de implementar (falhou por qual motivo) e o resultado final. No modo perguntando, o comando e o resultado esperado.
- Guardar o ID de cada executor: ele mesmo faz as correções. Sem `SendMessage` disponível, abrir um novo agente do mesmo modelo com o feedback e o diff anexados.

## 7. Validação

Por importância:
- **Alta:** um Opus revisa a microtask sozinho.
- **Média:** um Opus revisa em lote, várias microtasks de uma vez.
- **Baixa:** sem revisão por LLM. Se os testes passam e o diff bate com os critérios, aprova.

O revisor recebe só o **diff, os critérios, os testes e o relato de testes do executor**, não o repositório. Confere critérios, regras desta skill, se os testes existem e se o relato mostra que falharam antes de implementar (a ordem não aparece no diff, então vale o relato). Responde aprovado ou reprovado, com problemas objetivos.

Reprovado: enviar o feedback ao **mesmo executor** (SendMessage) e revalidar. Máximo **2 ciclos**; depois disso, registrar como pendência e seguir, pois o problema costuma estar no plano ou na spec.

## 8. Relatório final

Só quando tudo terminar. Curto: uma linha por microtask (modelo, ciclos), testes criados e o que ficou sem teste (com motivo), arquivos alterados, pendências que dependem de mim, e o comando para validar (`npm test`, `godot --check-only`, `pytest -x`) ou seu resultado se rodou no modo automático.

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
