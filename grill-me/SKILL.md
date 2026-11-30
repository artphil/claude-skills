---
name: grill-me
description: Interroga o usuário até esgotar o assunto e transforma a ideia (jogo, site, programa, texto ou documentação) em uma lista de tarefas pequenas e mensuráveis, salva como arquivo de spec. Use sempre que o usuário trouxer uma ideia crua, pedir para quebrar, planejar, destrinchar ou organizar um projeto em tarefas, ou disser algo como "grill me", "tenho uma ideia de...", "por onde começo", "quebra isso em partes", mesmo sem citar a palavra tarefa.
---

# Ideia em tarefas

Converte uma ideia em problemas menores que podem ser resolvidos de forma pontual ou que abrem uma nova rodada de discussão. Antes de gerar as tarefas, a skill interroga o usuário, uma pergunta por vez, até esgotar o assunto. O objetivo não é chegar à solução final, e sim dar ao usuário um mapa de próximos passos pequenos e verificáveis, sobre uma ideia já bem entendida.

## Princípios

- Cada tarefa deve ser claramente menor que a ideia original. Se uma tarefa ainda parece um projeto, quebre mais.
- Uma tarefa cabe em uma sessão de trabalho focada. Se exige "primeiro decidir X, depois fazer Y", são duas tarefas.
- Pergunte até esgotar o assunto: objetivo, público, escopo, restrições, ordem de prioridade, o que fica de fora. Esgotou quando novas respostas não mudariam mais a quebra em tarefas. O usuário pode encerrar antes ("chega", "pode gerar"); nesse caso, assuma o mais razoável e liste as suposições no arquivo.
- Só vira tarefa de discussão o que o usuário **adiar** (por exemplo, "decidir depois"). Dúvida que ele pode responder agora é perguntada, não empurrada para uma tarefa.

## Como fazer perguntas

Vale para qualquer pergunta feita ao usuário nesta skill, inclusive a de onde salvar o arquivo.

- Uma pergunta por vez. Espere a resposta antes de fazer a próxima, porque a resposta costuma mudar ou eliminar a seguinte. Não há limite de perguntas; o limite é o assunto esgotar.
- Ofereça **no máximo 2 opções de resposta**, curtas e distintas entre si, mais "Outra". Quando a pergunta tiver mais de duas saídas plausíveis, escolha as 2 mais prováveis e deixe o resto para "Outra".
- A última opção é sempre "Outra", com campo de texto livre. Se estiver usando a ferramenta AskUserQuestion, ela já adiciona essa opção automaticamente, então não crie uma "Outra" manual. Se a ferramenta não estiver disponível, escreva a pergunta no chat com as opções numeradas e termine com `3. Outra (descreva)`.

## Tipos de tarefa

- **Desenvolver**: produzir algo que funciona (código, mecânica, tela, script, protótipo).
- **Escrever**: produzir texto (capítulo, seção de documentação, descrição, roteiro).
- **Discutir**: resolver uma dúvida ou escolha. A saída é uma decisão ou uma lista de novas tarefas.

Outros tipos (pesquisar, revisar) são aceitos quando fizerem mais sentido, mas esses três cobrem a maioria dos casos.

## Como tornar uma tarefa mensurável

Cada tarefa precisa de um **critério de pronto** que qualquer pessoa consiga verificar sem interpretação. Prefira fatos observáveis:

- Desenvolver: "o jogador move o personagem com as setas e colide com paredes", "a página lista os 10 itens vindos do JSON".
- Escrever: "texto de ~800 palavras cobrindo A, B e C", "seção de instalação com 5 passos numerados".
- Discutir: "decisão registrada entre opção A e B, com motivo em 2 frases", "lista de 3 a 5 perguntas abertas priorizadas".

Evite critérios vagos como "melhorar", "ficar bom", "entender melhor".

## Fluxo

1. Leia a ideia. Identifique o objetivo, o tipo de projeto e o que está claro versus indefinido.
2. Interrogue o usuário sobre o que está indefinido, uma pergunta por vez, até esgotar o assunto (ver "Como fazer perguntas").
3. Quebre em tarefas pequenas, ordenadas de forma que as primeiras destravem as seguintes. Normalmente de 5 a 12 tarefas. Mais que isso indica que falta agrupar ou que a ideia deve ser dividida em duas specs.
4. Marque dependências só quando existirem de fato.
5. Transforme em tarefas do tipo Discutir apenas os pontos que o usuário adiou.
6. Salve o arquivo (ver abaixo) e responda com o caminho e uma linha de resumo.

## Onde salvar

1. Verifique se está em um repositório: `git rev-parse --show-toplevel`.
2. Se estiver, salve em `<raiz>/.claude/spec/<slug>.md`, criando a pasta se não existir. O slug é curto, em minúsculas e com hífens, e descreve o conteúdo (ex: `jogo-idle-pesca.md`, `docs-api-pagamentos.md`).
3. Se não estiver em um repositório, pergunte onde salvar antes de escrever, seguindo o formato de "Como fazer perguntas" (sugestões como a pasta atual ou a home, mais "Outra"). Não escolha um local por conta própria.
4. Se já existir um arquivo com esse nome, pergunte se deve atualizar ou criar outro. Não sobrescreva em silêncio.
5. Não faça commit nem push.

## Formato do arquivo

```markdown
# <Nome da ideia>

**Objetivo:** <uma frase>
**Tipo:** <jogo | site | programa | texto | documentação>

## Suposições
- <o que foi assumido porque o usuário encerrou as perguntas antes>

## Tarefas

### 1. <Título curto no imperativo>
- **Tipo:** Desenvolver | Escrever | Discutir
- **Importância:** baixa | média | alta
- **Modelo sugerido:** Haiku | Sonnet | Opus (mecânico e de baixo risco, lógica comum, arquitetura ou delicado)
- **Pronto quando:** <critério verificável>
- **Depende de:** <número da tarefa, ou omitir>

### 2. ...
```

Importância e modelo sugerido alimentam o planejamento da skill `dev`; omita o modelo em tarefas do tipo Escrever e Discutir. Para tarefas do tipo Discutir, acrescente **Gera:** descrevendo o que a discussão deve produzir (decisão, novas tarefas, perguntas).

## Resposta final

Curta: caminho do arquivo, quantidade de tarefas e, se houver, a tarefa de discussão mais importante para começar. Não repita o conteúdo do arquivo no chat.
