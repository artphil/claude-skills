# Java

## Arquivos de teste
`src/test/**`, classes `*Test.java`, `*Tests.java`, `*IT.java`.

## Padrão de testes
Padrão do usuário (vale quando o projeto não define outro; ver `CLAUDE.md` global):
- Classe de teste com `@DisplayName` em português descrevendo o que ela testa.
- Cada método de teste com `@DisplayName` em português, em uma linha, descrevendo o cenário.
- Nome do método em inglês, camelCase, no padrão `givenX_whenY_thenShouldZ`.
- Corpo dividido em três blocos com comentários `// Arrange`, `// Act`, `// Assert`.
- Teste existente fora do padrão que foi apenas tocado: não é achado de revisão. Mencione no relatório como observação e ofereça a refatoração.
- Cobertura: caminho novo ou alterado sem teste correspondente.

## Estilo
Config de checkstyle: `checkstyle.xml`, `config/checkstyle/*.xml`, ou o plugin no `pom.xml` / `build.gradle(.kts)`. Compare as regras (`module`) com as linhas adicionadas/alteradas: nomes, imports (sem `*`, sem não usados), tamanho de linha e método, javadoc, chaves, espaços. Cite a regra.

## Armadilhas (bugs)
- `Optional.get()` sem checagem; `NullPointerException` em retorno de mapa/repositório.
- `equals`/`hashCode` inconsistentes; comparação de `String`/boxed com `==`.
- Recurso não fechado (try-with-resources), transação ou lock sem liberação.
- Concorrência: coleção compartilhada não thread-safe, `SimpleDateFormat` estático.
- Stream consumido duas vezes; `Collectors.toMap` com chave duplicada.
- Exceção engolida em `catch`; import removido ainda usado.

## Segurança
SQL/JPQL concatenado, desserialização insegura, XXE, log de dado sensível, segredo em código, falta de autorização no endpoint.

## Comandos de teste
`mvn -q test -Dtest=<Classe>` ou `./gradlew test --tests <Classe>`. Sugerir apenas.

