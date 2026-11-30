# GDScript / Godot

- `snake_case` para variáveis e funções, `PascalCase` para classes e nodes.
- Não abrir o editor nem executar a cena (eu testo manualmente).
- Preferir tipagem estática, inclusive em signals quando possível.
- Testes: GUT (`addons/gut`, testes em `res://test/`, arquivos `test_*.gd`). Rodar pela linha de comando: `godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit`. Se o projeto não tiver GUT, perguntar antes de adicioná-lo.
- Validação: `godot --headless --check-only --script <arquivo>.gd` quando aplicável; cenas e o que for visual viram checklist manual.
