# Python

## Arquivos de teste
`tests/**`, `test_*.py`, `*_test.py`, `conftest.py`.

## Padrão de testes
Padrão geral (vale quando o projeto não define outro):
- Framework do projeto (`pytest` ou `unittest`); não misturar estilos no mesmo arquivo.
- Nome do teste descritivo em inglês, `test_<comportamento>_<cenario>` (ou `given_when_then` se o projeto adota).
- Corpo em Arrange, Act, Assert, com comentários quando o teste tiver mais de poucas linhas.
- Uma verificação de comportamento por teste; `pytest.mark.parametrize` em vez de laços com `assert`.
- Sem dependência de ordem, relógio ou rede reais (use fixtures/mocks).
- Cobertura: caminho novo ou alterado sem teste correspondente.

## Estilo
Config: `pyproject.toml` (`[tool.ruff]`, `[tool.black]`, `[tool.isort]`), `ruff.toml`, `.flake8`, `setup.cfg`, `tox.ini`, `.pylintrc`. Compare as regras ativas com as linhas alteradas (tamanho de linha, imports não usados/fora de ordem, nomes, docstrings exigidas). Cite a regra (ex.: `E501`, `F401`).

## Armadilhas (bugs)
- Argumento mutável como default (`def f(x=[])`).
- `except:` ou `except Exception: pass` engolindo erro; `is` para comparar valor.
- Closure em laço capturando a variável; `datetime` ingênuo versus com fuso.
- Recurso sem `with` (arquivo, conexão); `open` sem `encoding`.
- Iterador/gerador consumido duas vezes; modificar coleção durante a iteração.
- `async`: esquecer `await`, chamada bloqueante dentro de corrotina.
- Import removido ainda usado; símbolo inexistente no módulo.

## Segurança
`eval`/`exec`, `pickle`/`yaml.load` de entrada não confiável, `subprocess` com `shell=True` e entrada do usuário, SQL por f-string, `assert` como validação, segredo em código.

## Comandos de teste
`pytest <caminho>::<teste>` ou `python -m unittest <modulo>`. Sugerir apenas.

