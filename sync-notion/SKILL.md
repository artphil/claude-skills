---
name: sync-notion
description: Sincroniza arquivos relevantes do projeto com páginas do Notion com base em .claude/sync-notion.md. Use quando o usuário pedir sync-notion, sincronizar ou conferir projeto com Notion.
---

# sync-notion

Confere os arquivos relevantes do projeto e sincroniza com a página equivalente no Notion, uma página por vez, seguindo `.claude/sync-notion.md`. Hashes guardados no arquivo de config indicam o que mudou desde a última sincronização.

## 1. Configuração

Procure `.claude/sync-notion.md` na raiz do projeto.

**Se não existir:** crie o arquivo e faça as perguntas necessárias (AskUserQuestion quando possível) para preencher as seções abaixo. Só prossiga quando o usuário confirmar o conteúdo. Hashes ficam vazios até a primeira sincronização.

**Se existir:** leia e use como fonte da verdade.

Formato:

```md
# sync-notion

## Página raiz
<url ou id>

## Páginas
| Arquivo do projeto | Página no Notion (ID/URL) | Modo | Hash projeto | Hash Notion | Editada em |
|---|---|---|---|---|---|
| README.md | <id> | adaptado | | | |

Modo: `identico` (md igual) ou `adaptado` (apresentação diferente no Notion). Editada em: data de última edição da página no Notion, gravada na última sincronização.

## Regras de transformação
- (títulos, tabelas, blocos de código, links relativos, imagens, callouts, toggles, o que omitir)

## Profundidade
3

## Ignoradas
- <ID/URL da página do Notion> (motivo opcional)
```

- A página raiz é a base da árvore. As páginas mapeadas podem ser a raiz ou **descendentes dela em qualquer nível**. Por isso o mapeamento usa ID/URL, não só o título.
- **Profundidade** é quantos níveis abaixo da raiz a busca por páginas novas percorre (padrão 3). Páginas mais fundas só entram se estiverem mapeadas na tabela.
- Página nova é criada sob a raiz, a menos que o usuário indique outra página pai (pergunte na configuração se houver mais de uma área).

## 2. Tag e hashes

**Tag oculta:** a primeira linha de cada arquivo sincronizado do projeto é:

```
<!-- sync-notion vN AAAA-MM-DD -->
```

(`N` é a versão inteira e a data é de hoje, no formato `AAAA-MM-DD`; exemplo: `v3 2026-01-15`). Se o arquivo não tiver a tag, adicione como `v1` com a data de hoje. Se o arquivo tiver frontmatter obrigatório na primeira linha, pergunte onde colocar a tag e registre na config.

- Antes de propagar qualquer mudança de um arquivo, **incremente a versão e atualize a data** da tag. Só incremente quando houver algo a propagar ou o arquivo for alterado pela skill. Sem mudanças, não mexa na tag.
- A tag não vai para o Notion: ignore-a na conversão.

**Hashes (guardados na tabela de Páginas):**

- Nunca calcule hash "de cabeça": use sempre o shell, com `sha256sum` truncado em 12 caracteres.
- Hash do arquivo do projeto: conteúdo **sem a linha da tag**, para que a mudança de versão não conte como edição.

  ```bash
  tail -n +2 arquivo.md | sha256sum | cut -c1-12
  ```

- Hash da página do Notion: grave o conteúdo lido em um arquivo temporário (fora do projeto) já normalizado e aplique o mesmo comando:
  - só o corpo da página, sem título, propriedades, datas de edição, autores nem IDs de bloco;
  - quebras de linha `\n`, sem espaços no fim das linhas, sem linhas em branco repetidas e uma única quebra no fim do arquivo;
  - a mesma conversão para markdown em toda execução (a usada ao comparar com o arquivo do projeto).
- Ao fim de cada página sincronizada, **releia a página do Notion** e grave os dois hashes atuais e a data de última edição.

## 3. Panorama antes de sincronizar (somente leitura)

Antes de escrever qualquer coisa, leia todos os arquivos mapeados e as páginas correspondentes do Notion (sem alterar nada), calcule os hashes atuais e compare com os guardados. Percorra também a árvore abaixo da raiz, **até a profundidade configurada**, para achar páginas que não estão na tabela nem em Ignoradas.

**Pré-filtro:** para cada página mapeada, consulte primeiro a data de última edição. Se for igual à da coluna "Editada em" e o hash do projeto também for igual ao guardado, o item é OK sem baixar o conteúdo da página. Se a data diferir, baixe o conteúdo e compare o hash (a data pode mudar sem mudar o conteúdo).

O status é apenas comparação de hash:

- **OK:** os dois hashes atuais são iguais aos guardados.
- **Analisar:** o hash difere em pelo menos um dos lados. Também é Analisar tudo o que não tem hash para comparar: primeira sincronização, arquivo sem página no Notion, arquivo ausente no projeto e página do Notion fora da tabela e de Ignoradas.

Mostre uma tabela com uma linha por arquivo/página e esse status. **A lista é mostrada uma única vez**; não a reimprima depois de ajustes. Não tente decidir o que mudou nem de que lado nesta etapa; isso fica para a análise do fluxo por página.

**Depois da tabela, sempre** imprima exatamente esta linha:

> Você pode adicionar ou remover arquivos da lista.

Em seguida:

- **Com mudanças (algum Analisar):** pergunte se pode começar a sincronização.
- **Sem mudanças (tudo OK):** pergunte se o usuário deseja adicionar algum arquivo. Se não, encerre (a seção 7 não cita itens OK, então basta dizer que está tudo em dia).

Ajustes na lista, feitos a partir da resposta do usuário:

- **Remover** um item: apenas adiciona a página do Notion à seção Ignoradas e tira o arquivo da tabela. **Nenhum arquivo ou página é apagado de verdade.**
- **Adicionar** um ou mais arquivos: pergunte a página do Notion de cada um (existente, ou criar nova) e o modo, e inclua na tabela. Eles **entram no fluxo normal de sincronização** da seção 4, como qualquer item Analisar.

Aplicados os ajustes, não mostre a lista de novo. Se a resposta já confirmou o início (ou a pergunta era só sobre adicionar), vá direto ao fluxo; se trouxe só ajustes, confirme em uma frase o que mudou e pergunte se pode começar.

## 4. Fluxo por página

Processe em sequência os itens `Analisar` (incluindo os adicionados no passo anterior), sincronizando cada página antes de passar à próxima. Itens `OK` são pulados. Releia a página do Notion logo antes de escrever para garantir que não mudou desde o panorama.

A análise de cada item descobre o que aconteceu:

1. **Arquivo ausente no projeto:** pergunte: remover o mapeamento (registrando em Ignoradas, sem apagar a página), ou recriar o arquivo a partir do Notion.
2. **Sem página no Notion:** incremente a tag, crie a página com o conteúdo convertido, grave os hashes e siga.
3. **Página nova no Notion (fora da tabela):** siga a seção 6.
4. **Os dois existem:** converta o arquivo para o formato Notion e compare o conteúdo com a página:
   - Só o hash do projeto difere do guardado: incremente a tag e propague para o Notion.
   - Só o hash do Notion difere do guardado: pergunte o que fazer com cada trecho que não existe no projeto (seção 5).
   - Os dois diferem (ou não há hash guardado e os conteúdos divergem): mostre as diferenças e pergunte qual prevalece, trecho a trecho quando fizer sentido.
   - Conteúdo convertido idêntico ao da página, apesar do hash diferente: não escreva nada, só atualize os hashes.
5. Aplique apenas o que mudou (notion-update-page), sem reescrever a página inteira, para preservar comentários, menções e blocos do Notion.
6. Releia o Notion e atualize os hashes e a data de edição na tabela.

Anote para cada item o resultado (criado, alterado ou analisado sem alteração) para o resumo final.

## 5. Informação que existe só no Notion

Para cada trecho, pergunte:

- **Descartar:** sai do Notion na sincronização.
- **Atualizar o projeto:** mostre uma **prévia de como ficará o texto no arquivo** (trecho com contexto) e permita ajustes. Grave só após aprovação, incrementando a tag. Repita até aprovar.

## 6. Páginas novas no Notion

Para cada página fora da tabela e de Ignoradas, pergunte:

- **Sincronizar:** pergunte o caminho do arquivo (sugira um), crie o arquivo no projeto convertendo o Notion para md com a tag `v1`, mostre prévia para aprovação, adicione o mapeamento à tabela e grave os hashes.
- **Ignorar:** registre o ID/URL na seção Ignoradas para não perguntar de novo. Subpáginas de uma página ignorada também são ignoradas, a menos que o usuário diga o contrário.

## 7. Encerramento

Apresente apenas os itens que passaram pelo fluxo, em três grupos (omita grupos vazios):

- **Criados:** arquivos do projeto e/ou páginas do Notion criados.
- **Alterados:** arquivos do projeto (com a nova versão da tag) e/ou páginas do Notion atualizados.
- **Analisados e sem alteração:** itens que estavam em análise e nada precisou mudar.

**Não cite os itens que já estavam OK.** Se houve páginas ignoradas ou mapeamentos removidos, acrescente uma linha curta. Não execute testes, builds ou commits.

## Cuidados

- Se o conector do Notion não estiver disponível, avise e pare.
- Nunca apague página do Notion nem arquivo do projeto, nem mesmo ao "remover" da lista.
- Imagens e anexos: siga as regras de transformação; se não houver regra, pergunte uma vez e registre na config.
- Se a escrita no Notion falhar no meio de uma página, não grave os hashes dela e avise.