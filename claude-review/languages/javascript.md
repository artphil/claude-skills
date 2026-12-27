# JavaScript / TypeScript

## Arquivos de teste
`__tests__/**`, `*.test.{js,jsx,ts,tsx}`, `*.spec.{js,jsx,ts,tsx}`, `test/**`, `cypress/**`, `e2e/**`.

## Padrão de testes
Padrão geral (vale quando o projeto não define outro):
- Framework do projeto (Jest, Vitest, Mocha, Playwright); não misturar.
- `describe` para a unidade e `it`/`test` com frase de comportamento ("deve ... quando ...", ou o idioma do projeto).
- Corpo em Arrange, Act, Assert, com comentários quando o teste for longo.
- Sem dependência de ordem, timers ou rede reais (fake timers, mocks); `await` em toda asserção assíncrona.
- Sem `.only`/`.skip`/`fit`/`xit` esquecidos.
- Cobertura: caminho novo ou alterado sem teste correspondente.

## Estilo
Config: `eslint.config.*`, `.eslintrc*`, `package.json` (`eslintConfig`), `.prettierrc*`, `tsconfig.json` (`strict`). Compare as regras ativas com as linhas alteradas (aspas, ponto e vírgula, `no-unused-vars`, `eqeqeq`, ordem de imports). Cite a regra.

## Armadilhas (bugs)
- Promise sem `await`/`.catch` (rejeição não tratada); `async` dentro de `forEach`.
- `==` em vez de `===`; `NaN`/`undefined`/`null` não tratados; `||` onde se queria `??`.
- Estado React mutado direto; `useEffect`/`useMemo` com dependências faltando; `key` instável em listas.
- Closure em laço com `var`; `this` perdido em callback.
- Mutação de argumento/objeto compartilhado; `parseInt` sem radix.
- TypeScript: `any` escondendo erro, asserção `as` forçada, `!` sem garantia.
- Import removido ainda usado; símbolo inexistente no módulo.

## Segurança
`eval`/`new Function`, `innerHTML`/`dangerouslySetInnerHTML` com entrada do usuário, XSS por concatenação, `child_process` com entrada do usuário, segredo em código ou em bundle do cliente, `Object.assign`/merge profundo com entrada (prototype pollution).

## Comandos de teste
`npx jest <arquivo>`, `npx vitest run <arquivo>` ou `npm test -- <arquivo>`. Sugerir apenas.

