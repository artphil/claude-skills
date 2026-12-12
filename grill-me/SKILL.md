---
name: grill-me
description: Interroga o usuário, uma pergunta por vez, para transformar uma ideia (jogo, site, programa, texto, documentação) em um documento amplo, que cobre o máximo de partes sem esgotar nenhuma. Sugere o melhor formato para o tipo (GDD para jogo, PRD para site e programa, outline para texto, plano para documentação) ou o brief genérico, e pergunta onde salvar (padrão .claude/brief/). Também continua ou deriva de um documento existente e aprofunda um assunto pontual (atualizando a seção, criando um documento ou extraindo a seção para um arquivo), a pedido do usuário ou da skill spec. Use quando o usuário pedir "grill me", trouxer uma ideia crua ou quiser estruturar uma ideia antes de planejar. Não gera tarefas: para isso existe a skill spec.
---

# grill-me

Transforma uma ideia em um documento (brief genérico, GDD, PRD etc.), por perguntas sequenciais. No modo completo é amplo: cobre o máximo de partes da ideia, sem esgotar nenhuma. A profundidade vem do modo tema, chamado pela `spec`. Não cria tarefas (isso é a skill `spec`).

## Perguntas

- Uma por vez. Espere a resposta.
- Com respostas plausíveis e finitas: 2 a 5 opções curtas, contando "Outro" quando couber (não em sim/não). A mais provável primeiro. Pergunta aberta: texto livre.
- Com AskUserQuestion, até 4 opções próprias (ela adiciona "Outra"). Sem a ferramenta, opções numeradas no chat, a última "Outro (descreva)".
- Resposta vaga: reformule uma vez com exemplo. Persistindo, vai para Perguntas em aberto.
- Mudou uma resposta: atualize só o que dependia dela.
- Não pergunte o que já se sabe. Se for provável mas incerto, confirme.
- Respostas contraditórias: aponte e peça a decisão.

## Início: ideia nova ou base

Antes de tudo, pergunte (2 opções mais "Outro"): **ideia nova** ou **usar uma base**. Não pergunte se o usuário já disse (ex: "aprofundar o loop central do GDD"); vá direto ao caminho certo. Chamada pela `spec` entra direto no modo tema.

- **Ideia nova:** modo completo, abaixo.
- **Usar uma base:** liste os documentos de `.claude/brief/` (só a raiz) com o estado de cada um (partes definidas e em aberto), ou aceite um caminho indicado pelo usuário. Depois de escolhido, pergunte o que fazer:
  - **Completar:** pergunte só as partes `em aberto` e as Perguntas em aberto, atualizando o mesmo arquivo.
  - **Aprofundar um assunto:** modo tema, abaixo, a partir de uma seção do documento.
  - **Derivar uma ideia nova:** crie uma cópia do documento com outro slug, como ponto de partida (ex: sequência ou variante). Confirme com o usuário o que se mantém e pergunte só o que muda. Formato e local seguem "Formato e local", com o formato da base como sugestão.

## Modo completo (ideia nova)

1. Ideia e tipo (jogo, site, programa, texto, documentação ou outro). Livro, conto, roteiro e artigo são **texto**; o livro tem partes próprias (abaixo).
2. Formato e local (ver abaixo). Vem logo após o tipo, porque o formato orienta as perguntas seguintes.
3. Núcleo: motivação, objetivo, público, sucesso.
4. Partes do tipo, com uma ou duas perguntas por parte, só para saber o que ela é e se está definida. Não aprofunde:
   - **Jogo:** gênero e referências, loop central, mecânicas e controles, progressão, economia, conteúdo, UI, arte e áudio, plataforma, monetização, salvamento.
   - **Site:** conversão, jornadas, páginas, conteúdo, funcionalidades, visual, acessibilidade e SEO, stack, integrações.
   - **Programa:** usuários, casos de uso, entradas e saídas, dados, interfaces, integrações, stack, desempenho, segurança, erros e casos limite.
   - **Texto:** formato, premissa ou tese, tom, estrutura e extensão, personagens ou argumentos, fontes, prazo.
   - **Livro** (texto longo): sinopse, gênero e referências, narrador e tom, personagens e arcos, mundo ou cenário, estrutura em capítulos, linha do tempo, extensão e prazo.
   - **Documentação:** leitor, escopo, estrutura, fontes de verdade, exemplos, formato, manutenção.
   - **Outro:** monte as partes com o usuário.
5. Limites: escopo mínimo, fora de escopo, prioridades, restrições, riscos e dependências.
6. Revisão: mostre o documento, pergunte "falta alguma parte?" e confirme.

Parte que o usuário não sabe ou quer deixar para depois fica como "em aberto" e vai para Perguntas em aberto, sem insistir. Encerre quando todas as partes foram tocadas e a revisão não trouxer nada novo, ou com "chega".

## Formato e local

Pergunte os dois logo após o tipo, um por vez, no padrão de "Perguntas".

**Formato.** Sugira o melhor para o tipo (primeira opção, marcada como recomendada), com o brief genérico como alternativa, mais "Outro":

| Tipo | Sugestão | Alternativa |
|------|----------|-------------|
| Jogo | GDD (Game Design Document) | brief genérico |
| Site, programa | PRD (documento de requisitos do produto) | brief genérico |
| Texto, livro | Outline (estrutura do texto; no livro, a estrutura em capítulos) | brief genérico |
| Documentação | Plano de documentação | brief genérico |
| Outro | brief genérico | formato proposto pelo usuário |

Se o contexto indicar outro formato melhor (ex: um jogo pequeno para game jam), pode sugeri-lo no lugar. O usuário pode pedir mais de um; nesse caso, o primeiro é o principal e os demais são derivados dele no fim.

**Local.** Sugira `.claude/brief/<slug>.md` como padrão para qualquer formato e pergunte se o usuário quer mudar (manter, ou "Outro" com o caminho). Fora de repositório, pergunte onde salvar, sem padrão.

O formato escolhido define o título do arquivo, o nome das seções e a ordem (ver "Formato"). As perguntas são as mesmas partes do tipo, só que cada parte vira uma seção do documento.

## Modo tema (aprofundar um assunto)

Chamado pela `spec` (uma discussão do índice) ou pelo usuário (uma seção de um documento, sem acionar a `spec`). Aprofunde só nesse assunto: decisões, regras, casos, escopo e riscos, o bastante para virar tarefas bem definidas. Se for grande, proponha dividi-lo e trate um por vez. Encerre quando não restar dúvida que bloqueie tarefas, ou com "chega".

**Chamado pela `spec`:** salve o brief do tema em `.claude/brief/<slug>/<tema>.md` e devolva à `spec` o caminho e um resumo curto das decisões e do que continuou em aberto.

**Chamado pelo usuário:** antes de salvar, pergunte o destino (3 opções mais "Outro"):

1. **Atualizar a seção no documento original.** Amplie a própria seção, para assunto que cabe ali. Atualize `Estado`, Decisões tomadas e Perguntas em aberto.
2. **Extrair para um novo arquivo e ampliar.** Crie o arquivo do tema e troque o corpo da seção original por um resumo de 1 a 3 frases e um link relativo (`Detalhes: [<tema>](<caminho>)`). Mantenha o título da seção e a linha `Estado`.
3. **Criar um novo documento.** Arquivo independente sobre o assunto; o original não muda.

Nas opções 2 e 3, o local padrão é `.claude/brief/<slug>/<tema>.md` (o mesmo dos briefs de tema), com a pergunta se quer mudar. O arquivo usa o formato de "Brief de tema", ou o de "Estrutura de capítulo" quando o assunto é um capítulo de livro ou uma seção de texto. Ao fim, diga o que mudou e que, para virar tarefas, use a skill `spec`.

## Arquivo

- Modo completo: o local escolhido em "Formato e local" (padrão `<raiz>/.claude/brief/<slug>.md`, com `<raiz>` de `git rev-parse --show-toplevel`). Modo tema: `<raiz>/.claude/brief/<slug>/<tema>.md` (chamado pela `spec`, sempre; chamado pelo usuário, esse é o padrão e ele pode mudar), mesmo que o documento principal esteja em outro lugar. Nomes em kebab-case.
- Crie ao fim do primeiro bloco e atualize a cada bloco, para uma interrupção não perder nada.
- Se já existir: continuar, criar `-2` ou substituir. Nunca sobrescreva em silêncio.
- Sem commit nem push.

## Formato

Vazio: `nenhuma` ou `n/a`. A `spec` lê qualquer formato por conteúdo, mapeando as seções para escopo, partes e pendências. Para ela saber o que virar tarefa, **toda parte** (seção de parte) termina com a linha `Estado: definida` ou `Estado: em aberto`, em todos os formatos.

### Brief genérico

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

### Formatos estruturados (GDD, PRD, outline, plano)

Mesma informação do brief, na estrutura do formato. Título: `# <GDD | PRD | Outline | Plano de documentação>: <Nome>`.

```markdown
# GDD: <Nome do jogo>

## Visão
Resumo, motivação, objetivo, público, critérios de sucesso.

## Escopo
### Escopo mínimo (MVP)
### Fora de escopo
### Prioridades

## <Parte 1, ex: Loop central>
O que é, em 1 a 3 frases.
Estado: definida | em aberto

## <Parte 2>
...

## Restrições, riscos e dependências

## Decisões tomadas
- <decisão> (motivo)

## Perguntas em aberto

## Suposições
```

Variações por formato:
- **GDD (jogo):** partes de jogo como seções (gênero e referências, loop central, mecânicas e controles, progressão, economia, conteúdo, UI, arte e áudio, plataforma, monetização, salvamento). Escopo mínimo chama-se "MVP".
- **PRD (site, programa):** "Visão" vira "Problema e objetivo"; partes do tipo como requisitos (funcionais e não funcionais).
- **Outline (texto):** partes viram a estrutura do texto, na ordem de leitura (premissa ou tese, tom, capítulos ou argumentos). No livro, cada capítulo é uma parte, com 1 a 3 frases e `Estado`; o detalhamento de um capítulo é um aprofundamento (modo tema).
- **Plano de documentação:** partes viram as seções planejadas do documento, na ordem do leitor.

### Brief de tema

```markdown
# <Tema> (parte de <slug>)

## Decisões
- <decisão> (motivo)
## Detalhamento
## Escopo
## Riscos e dependências
## Perguntas em aberto
```

### Estrutura de capítulo

Para aprofundar um capítulo de livro ou uma seção de texto. As perguntas cobrem o que cada bloco precisa, uma por vez.

```markdown
# <Capítulo N: título> (parte de <slug>)

## Objetivo do capítulo
O que muda na história ou no argumento ao fim dele.
## Resumo
## Estrutura
### 1. <cena ou seção>
Objetivo, quem está presente, o que acontece, como termina.
### 2. ...
## Personagens e arcos
Quem aparece e o que muda para cada um.
## Ligações
Com o capítulo anterior (o que herda) e o seguinte (o que deixa em aberto).
## Decisões
- <decisão> (motivo)
## Perguntas em aberto
```

## Resposta final

Modo completo: caminho do arquivo, formato, quantas partes ficaram definidas e quantas em aberto, e "Para virar tarefas, use a skill spec." (se o arquivo não estiver em `.claude/brief/`, diga que é preciso indicar o caminho). Modo tema chamado pela `spec`: só o que ela precisa (caminho e resumo). Chamado pelo usuário: o destino escolhido, o que mudou e o caminho.
