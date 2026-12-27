# Fluxo com agentes (trabalho grande ou ambíguo)

Ler só quando o trabalho for grande ou ambíguo. As regras de testes primeiro, de execução e gerais do `SKILL.md` valem aqui também.

## Planejamento

Agente **Opus** (effort medium; **high** se a spec for muito grande, ambígua ou arquitetural). Ler só o código relevante e devolver um plano **compacto** (tabela ou lista curta, sem prosa) com:

- **Decisões do dono:** lista das decisões que dependem de mim, cada uma com a recomendação do planejador. A execução **só começa depois da minha resposta**. O que virar texto de spec vai para `.claude/dev-pendente.md`, sem editar a spec; depois da minha resposta, o coordenador propõe a atualização da spec e grava com a minha aprovação.
- **Microtasks** que:
  - sejam agrupadas quando triviais e relacionadas (ex: renomear + ajustar imports), evitando microtasks minúsculas;
  - tenham: título, arquivos, dependências, critérios de aceite verificáveis, testes a escrever primeiro (ou motivo de não caber), importância (baixa, média, alta) e modelo recomendado.

Também definir os testes da tarefa global (integração) quando couberem. Um agente os escreve antes das microtasks (no modelo recomendado no plano), e eles são rodados no fim.

Modelo:
- **Haiku:** mecânico e de baixo risco (boilerplate, renomear, texto, config simples).
- **Sonnet:** lógica comum, features e refactors médios. Também onde o teste mistura cálculo de float ou paridade com outro sistema, mesmo que o resto seja simples.
- **Opus:** arquitetura, lógica delicada, segurança, concorrência, performance, ou tarefa da qual outras dependem.

Na dúvida, subir um nível se a importância for alta.

**Arquivo de estado:** o coordenador mantém `.claude/dev-estado.md` com o plano, o estado de cada microtask (ciclo, aprovada, pendência) e as decisões do dono. Atualizar a cada mudança de estado. Retomar depois de uma interrupção é ler esse arquivo. Não commitar (avisar para ignorá-lo no git).

## Execução

- Um agente por microtask, no modelo do plano, em paralelo quando não houver dependência.
- Paralelo só com **conjuntos de arquivos disjuntos** (incluindo arquivos de teste). O plano deve garantir isso; se duas microtasks tocam o mesmo arquivo, rodar em sequência.
- Cada agente recebe **só**: a microtask, os critérios, os testes a escrever, os arquivos relevantes, o modo de execução, as regras de testes, de execução e gerais do `SKILL.md` e o arquivo de referência da stack dele.
- **O executor roda só o teste da sua microtask** (ex: o script dele no GUT, um arquivo no pytest). A suíte completa é rodada apenas pelo coordenador, ao fim de cada onda de microtasks. Executores paralelos rodando a suíte inteira geram colisão e falhas que são de outro agente.
- Cada executor devolve, além do diff, um relato curto de testes: o que escreveu, o resultado antes de implementar (falhou por qual motivo) e o resultado final. No modo perguntando, o comando e o resultado esperado. Em correções, informar **trecho e número de linha de cada ponto corrigido**; "feito" sem isso não vale.
- Divergência de spec encontrada pelo executor volta ao coordenador, que leva ao dono (regra "Parar na divergência").
- Guardar o ID de cada executor: ele mesmo faz as correções. Sem `SendMessage` disponível, abrir um novo agente do mesmo modelo com o feedback e o diff anexados.
- **Escalar o modelo:** se o executor reprova no 1º ciclo por problema de qualidade de teste, o 2º ciclo vai para um agente do modelo acima (com o feedback e o diff anexados).

## Validação por microtask

Por importância:
- **Alta:** um Opus revisa a microtask sozinho, **com acesso ao repositório**. No modo automático, ele roda o código e os testes em uma **cópia descartável** (scratchpad, nunca no repositório), inclusive mutantes para ver se os testes falham quando deveriam. No modo perguntando, lista os comandos que rodaria.
- **Média:** um Opus revisa em lote, várias microtasks de uma vez, só com o diff.
- **Baixa:** sem revisão por LLM. Se os testes passam e o diff bate com os critérios, aprova.

Sem acesso ao repositório (média), o revisor recebe só o **diff, os critérios, os testes e o relato de testes do executor**. Confere critérios, regras do `SKILL.md`, se os testes existem e se o relato mostra que falharam antes de implementar (a ordem não aparece no diff, então vale o relato).

**A 1ª revisão devolve a lista completa**, separada em:
- **Bloqueia:** comportamento errado ou cobertura insuficiente. Só isso reprova e gera ciclo.
- **Estilo:** nomes, mensagens, linhas em branco etc. Não gera ciclo; o executor resolve tudo de uma vez ao final, sem nova revisão.

Reprovado: enviar os itens que bloqueiam ao **mesmo executor** (SendMessage) e revalidar. As revisões seguintes verificam **só os itens abertos e regressões**, sem procurar problemas novos. Máximo **2 ciclos** por microtask; depois disso, registrar como pendência e seguir, pois o problema costuma estar no plano ou na spec.

## Revisão final independente

Com todas as microtasks aprovadas, despachar um subagente **Opus com contexto limpo** para revisar o conjunto. O prompt traz **só o alvo**: o diff total e a spec (ou os critérios). Ele tem leitura do repositório (chamadores, tipos); no modo automático, pode rodar os testes em cópia descartável. **Não repassar** o que foi concluído, tentado, descartado ou dado como resolvido, para o revisor não herdar a intenção da implementação.

Agrupar o resultado por criticidade. Para cada problema: resumo curto e a melhor correção sugerida. Problemas reais voltam ao executor da microtask correspondente, com **no máximo 1 ciclo de correção** após a revisão final; o que sobrar vira pendência no relatório.

Rodar a revisão na mesma sessão que implementou não conta como revisão independente e não deve ser reportado como tal.
