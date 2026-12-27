# GDScript (Godot 4)

## Arquivos de teste
`test/**`, `tests/**`, `test_*.gd` (GUT: classe com `extends GutTest`, métodos `test_*`).

## Padrão de testes
Padrão geral (vale quando o projeto não define outro):
- Framework do projeto (GUT ou gdUnit4); não misturar estilos no mesmo arquivo.
- Método `test_<comportamento>_<cenario>`; classe `extends GutTest` no arquivo `test_<alvo>.gd`.
- Corpo em Arrange, Act, Assert, com comentários quando o teste tiver mais de poucas linhas.
- Instâncias criadas no teste liberadas com `autofree()`/`autoqfree()` (ou `add_child_autofree`); sem vazar nós.
- Sem dependência de tempo real: use `await wait_frames(n)` ou `watch_signals` em vez de `await get_tree().create_timer(...)` longo.
- Dublês com `double()`/`stub()` do GUT em vez de tocar recursos reais (rede, disco do usuário).
- Cobertura: caminho novo ou alterado sem teste correspondente.
- O GUT **ignora em silêncio** um script de teste com erro de parse: rodar com `-gselect=<nome>` e conferir que o script carregou e executou testes.
- Variáveis de teste tipadas (`var x := Foo.new()`), senão literais de array e dicionário não convertem para os tipos tipados.

## Estilo
Config: `.gdlintrc`/`gdlintrc` e `.gdformatrc` (gdtoolkit), `.editorconfig`. Compare com as linhas alteradas (nomes em `snake_case`, classes em `PascalCase`, constantes em `CONSTANT_CASE`, ordem de membros, tipagem estática se o projeto exige). Cite a regra do gdlint quando houver.

## Armadilhas (bugs)
- Nó acessado antes de entrar na árvore (`get_node`/`$Node` em `_init`; use `_ready` ou `@onready`).
- `queue_free()` seguido de uso do nó no mesmo frame; usar instância liberada (`is_instance_valid`).
- Sinal conectado duas vezes ou nunca desconectado ao liberar o nó; `connect` sem checar `is_connected` quando o setup repete.
- `await` em função que o chamador não espera (retorno vira `GDScriptFunctionState`/coroutine ignorada).
- Operações de `Dictionary`/`Array` durante iteração; `Array`/`Dictionary` passados por referência e alterados sem `duplicate()`.
- `JSON.parse_string` retorna `null` em erro e números como `float` (conversão para `int` e ids); `JSON.stringify` e chaves não string.
- `get_node` com caminho errado/nulo sem checagem; `load()` de caminho inexistente em tempo de execução.
- Divisão inteira silenciosa (`int / int`); comparação de `float` com `==`.
- O parser de JSON do Godot erra o último dígito de números de 17 dígitos: nunca comparar com `==` o que veio de JSON.
- Regex com `$` aceita quebra de linha final: usar `\z`.
- Reimplementação de algo que o motor já oferece (nodes, resources, singletons nativos): apontar quando houver equivalente nativo claro.
- `_process` versus `_physics_process`: lógica de física em `_process`, e `delta` ignorado.
- Cena/recurso carregado por `load` em laço quente (use `preload` ou cache).

## Segurança
`OS.execute`/`OS.shell_open` com entrada do usuário, `str_to_var`/`bytes_to_var` com objetos de entrada não confiável (`allow_objects`), carga de `.pck`/`.tscn`/`.tres` baixados, caminho `user://` montado com entrada externa (travessia de diretório), segredo/chave em código ou em recurso exportado.

## Comandos de teste
GUT pela linha de comando: `godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://test -gselect=<arquivo>` (ajuste ao projeto). Sugerir apenas.

