# GDD (só jogo)

Ler só ao consolidar um jogo. O GDD é documento final e enxuto: só decisões tomadas, sem `Estado`, sem discussão, sem "em aberto". Parte sem decisão não aparece (fica em Pendências do índice da spec).

## Modelo

```markdown
# <Nome do jogo>: GDD

## Visão
Conceito, pilares, público, plataforma.

## Loop central
## Mecânicas e controles
## Progressão
## Economia
## Conteúdo
## Interface e fluxo de telas
## Arte e áudio
## Tecnologia
## Monetização
## Salvamento
## Escopo
MVP, fora de escopo, prioridades.
```

Inclua só as seções com decisão; acrescente outras quando o projeto pedir.

## Tamanho e divisão

O `docs/gdd.md` **sempre existe** e é o mapa e a entrada. Seção grande vai para `docs/gdd/`, com link no `gdd.md`.

**Medir com o shell**, sem abrir os arquivos inteiros:

```bash
wc -l docs/gdd.md docs/gdd/*.md
awk '/^## /{if(t)print n,t;t=$0;n=0;next}{n++}END{print n,t}' docs/gdd.md   # linhas por seção
```

| Gatilho | Limite | Ação |
|---------|--------|------|
| Seção dentro do `gdd.md` | mais de 80 linhas, ou mais de 3 subseções com decisões próprias | extrair para `docs/gdd/<secao>.md` |
| `gdd.md` inteiro | mais de 300 linhas, mesmo após extrair | extrair a próxima maior seção, até ficar abaixo de 300 |
| Arquivo extraído | mais de 200 linhas | virar índice e dividir por subseção em `docs/gdd/<secao>/<sub>.md` |

- Profundidade máxima de 3 níveis. Seção extraída não volta para dentro do `gdd.md`, mesmo que encolha.
- No `gdd.md`, a seção extraída mantém o título, um resumo de 1 a 3 linhas com a decisão central e `Detalhes: [<seção>](gdd/<secao>.md)`.
- O arquivo extraído começa com `# <Seção> (GDD)` e segue as mesmas regras do GDD.
- A fonte da verdade é o arquivo extraído. Atualize o resumo do `gdd.md` só quando a decisão central mudar, para não duplicar conteúdo.
- Nomes em kebab-case, links relativos. Atualize o rastreio do `index.md` e a `Origem` das tarefas para o arquivo real.
- **Proponha a divisão no passo de aprovação da consolidação**, mostrando qual seção sai e o novo arquivo. Nunca divida sem aprovação.
- A mesma regra de 80 e 300 linhas vale para os arquivos de área em `docs/spec/<slug>/`.

## Leitura ao atualizar

Leia o `gdd.md` (é o mapa) e só os arquivos extraídos das seções afetadas pelas decisões novas. Não abra os demais.
