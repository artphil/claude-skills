# GDScript / Godot

- `snake_case` para variáveis e funções, `PascalCase` para classes e nodes.
- Não abrir o editor nem executar a cena (eu testo manualmente).
- Preferir tipagem estática, inclusive em signals quando possível.
- Testes: GUT (`addons/gut`, testes em `res://test/`, arquivos `test_*.gd`). Rodar pela linha de comando: `godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit`. Se o projeto não tiver GUT, perguntar antes de adicioná-lo.
- Validação: `godot --headless --check-only --script <arquivo>.gd` quando aplicável; cenas e o que for visual viram checklist manual.

## Antes de implementar: o motor já resolve?

Para cada tarefa, procurar na API do Godot (docs da versão do projeto, `class_name` e nodes/resources/singletons nativos) algo que cubra o que precisa.

- **Resolve por completo:** usar a ferramenta do motor. Não reimplementar.
- **Resolve em parte:** pesar o ganho de usar a ferramenta só nos pontos que ela cobre. Se for usar, avaliar uma camada de abstração fina por cima (para o resto do código não depender do detalhe do motor) ou, se o custo de adaptar for maior que o ganho, não usar.
- **Não resolve ou não existe:** implementar do zero.

No relatório, dizer em uma linha qual caminho foi escolhido e qual recurso do motor foi considerado.

## Armadilhas conhecidas

- O GUT **ignora em silêncio** um script de teste com erro de parse. Rodar sempre com `-gselect=<nome>` e confirmar que o script foi carregado e executou testes.
- Variáveis de teste com tipo (`var x := Foo.new()`), senão literais de array e dicionário não convertem para os tipos tipados.
- O parser de JSON do Godot erra no último dígito de números de 17 dígitos: nunca comparar com `==` o que veio de JSON.
- Regex com `$` aceita quebra de linha final: usar `\z`.
