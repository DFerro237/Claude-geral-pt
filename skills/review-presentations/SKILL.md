---
name: review-presentations
description: >-
  Faz o pente fino de padronização em deck PowerPoint pronto (termos, fonte, itálico, posição de
  título e rodapé, digitação, gramática e links), com registro de erros em planilha e confirmação de
  cada achado antes de alterar. Acione quando o pedido disser "passa o pente fino", "revisa o padrão
  desse deck", "confere a formatação", "vê se está tudo padronizado" ou "procura erro de digitação
  nos slides", mesmo que o deck pareça pronto para envio. Não serve para revisar argumento ou
  narrativa (create-professional-presentations).
---

# Revisão de apresentações

Conferência de deck pronto, quando o conteúdo já foi decidido e o que está em jogo é acabamento: a mesma coisa escrita de dois jeitos, fonte que escapou, título 2 pt fora do lugar, link que não leva a lugar nenhum.

Isso importa porque erro de acabamento tem custo desproporcional. Ninguém questiona a tese por causa de um `Prozo estimado`, mas todo mundo repara, e a atenção sai do argumento.

Carregue também a skill nativa `pptx` para as ferramentas de arquivo, e a skill de marca do cliente quando houver, porque é dela que vem a paleta e a tipografia oficiais.

## O princípio que orienta tudo

**Você não decide o que é certo. Você acha divergência e leva ao usuário.**

Um deck pode divergir do template de propósito, e um slide pode estar congelado por decisão anterior. Por isso a skill nunca corrige direto: identifica, apresenta em tabela, espera confirmação. O custo de perguntar é uma mensagem. O custo de "consertar" o que era intencional é refazer trabalho aprovado.

## 1. Confirme o escopo antes de olhar o arquivo

Pergunte quais dimensões revisar. Não comece sem isso, porque varrer tudo em deck grande gera lista longa e cara, e boa parte pode não interessar.

Dimensões disponíveis, com o prefixo de ID de cada uma:

| ID | Dimensão | O que verifica |
|---|---|---|
| `G` | Grafia e digitação | Typo, acento, concordância, espaço múltiplo (inclusive após pontuação e com espaço inquebrável), hífen de quebra colado à palavra |
| `N` | Nomenclatura e termos | Uma grafia por termo, formato único de data, chamada de anexo padronizada |
| `F` | Fonte | Um typeface só, inclusive dentro de tabela |
| `I` | Itálico | Termo em inglês em itálico, sigla e nome próprio em redondo |
| `A` | Alinhamento e grid | Título, subtítulo e rodapé na mesma coordenada dentro do bloco |
| `R` | Rodapés e referências | Linha de fonte e notas numeradas alinhadas |
| `L` | Links | Link resolve, rótulo bate com o destino, anexo tem retorno |
| `U` | Números e unidades | Espaçamento de moeda, plural, o mesmo número batendo entre slides |
| `C` | Cores | Um tom por função, sem variante próxima de cor já usada |
| `E` | Exibit | Título, fonte e rótulo de eixo presentes e consistentes |
| `H` | Higiene do arquivo | Slide vazio, forma órfã, resíduo de edição |

Pergunte também se algum slide está congelado, ou seja, se há alguma parte que não deve ser tocada. Se houver, respeite de forma absoluta: nem alinhamento, nem tamanho, nem posição.

## 2. Fixe a referência de julgamento

Antes de chamar qualquer coisa de erro, defina contra o que está comparando.

**Procure uma planilha de revisão anterior no projeto**, normalmente em `04.Materiais_e_Fontes` ou em `06.Outputs`, onde esta skill a grava (nome com `Erros identificados`). A aba "Padrões" dela registra o canônico já acordado. Trate como norma estabelecida e não reabra a discussão: se lá está escrito que `tranche` fica em redondo, não proponha itálico.

**Sem planilha anterior, derive do próprio deck.** Apure o padrão dominante, não o do template, porque o arquivo vigente vence o template na cadeia de precedência do projeto. Apure **por bloco**: slides de conteúdo e anexos costumam ter grid diferente, e isso é estrutura, não erro. Capa e divisórias quase sempre fogem do grid por desenho.

Quando o dominante do deck divergir de um padrão registrado antes, reporte a divergência em vez de escolher sozinho qual vale.

## 3. Inspecione

Os scripts ficam na pasta desta skill, não na do projeto. Chame pelo caminho completo:

```bash
python "<pasta da skill>/scripts/inspecionar.py" "caminho/do/deck.pptx"
```

Devolve o inventário completo: texto por parágrafo, fonte por run, itálico, posição, tamanho e modo de ajuste de cada forma, hyperlinks com destino resolvido, e as checagens automáticas de moeda, data e variante de grafia. A saída vem em seções marcadas com o prefixo da dimensão, então leia só as do escopo confirmado. Use `--texto` quando precisar do texto integral para a revisão de digitação e gramática, e `--slides` para limitar a varredura. O número de slide, aqui e nos demais scripts, é a posição exibida no PowerPoint, e não o número do arquivo interno, que deixa de bater quando os slides são reordenados.

Leia o resultado com desconfiança. Antes de registrar qualquer achado, consulte `references/armadilhas.md`, que lista os falsos positivos que já custaram retrabalho, como Arial que é fonte de marcador e não de texto, e sobrescrito que existe como atributo e não como caractere.

## 4. Apresente no chat e pare

Monte uma tabela por categoria, no chat, com estas colunas:

```
ID | Slide | Está | Deveria ser | Recomendação
```

`Recomendação` assume **corrigir**, **dúvida** ou **não corrigir**, e é sua leitura, não a decisão. Use dúvida quando as duas formas forem defensáveis e a escolha for de estilo, não de correção.

Cite o trecho literal em "Está". O usuário precisa reconhecer o texto dele para julgar rápido.

**Não altere nada até a confirmação.** Se ele mandar corrigir só parte, ou reclassificar um item, é isso que vale.

Quando a explicação de um achado não couber na linha da tabela, ofereça detalhar em vez de encher a célula. Divergência estrutural, como dois formatos de subtítulo entre blocos, quase sempre precisa de parágrafo próprio.

### Espaço múltiplo tem tratamento próprio

Sequência de espaços pode ser layout proposital (pseudo-coluna, quebra manual, recuo), e corrigi-la desmonta o que alguém montou. O `inspecionar.py` devolve a dimensão `G` em duas listas:

| Lista do script | Recomendação na tabela | O que fazer |
|---|---|---|
| Typo provável | corrigir | Igual a qualquer outro erro |
| Possível formatação proposital | dúvida | Mostre no chat o parágrafo inteiro e as linhas vizinhas da mesma forma, e **pergunte** |

Nunca corrija um item da segunda lista sem resposta, e não mostre só um recorte: é o alinhamento entre as linhas inteiras que revela a pseudo-coluna. Se o usuário confirmar que é proposital, o item vai para "Não corrigidos" com motivo `Decisão do usuário`, e o padrão vai para "Padrões".

## 5. Aplique o que foi aprovado

Trabalhe sobre cópia no destino de outputs, preservando o arquivo-base, salvo instrução de editar no próprio arquivo.

Use os helpers de `scripts/editar.py`. Eles existem porque o texto do PowerPoint vive fragmentado em runs, e `foodservice` pode estar partido em `food` e `service`. Substituição direta no XML erra nesses casos e destrói formatação.

Ordem do menos ao mais invasivo: texto, itálico, posição, links. Assim, se algo quebrar, o último passo aplicado é o suspeito.

## 6. Verifique em três camadas

```bash
python "<pasta da skill>/scripts/verificar.py" "original.pptx" "corrigido.pptx" \
  --proibido "trecho errado 1,trecho errado 2" \
  --esperado "forma corrigida 1,forma corrigida 2" \
  --congelado 5
python "<pasta da skill>/scripts/linhas.py" "original.pptx" "corrigido.pptx"
```

Passe em `--proibido` os trechos que não podem mais existir e em `--esperado` as formas corrigidas, senão a camada estrutural não tem contra o que conferir. `--congelado` recebe os slides que o usuário mandou não tocar, e qualquer movimento neles vira erro em vez de observação.

- **Estrutural:** nenhum resíduo das formas erradas, todos os links resolvendo, cada rótulo apontando para o destino que anuncia.
- **Formatação:** comparação run a run. Qualquer tamanho, cor, negrito ou itálico alterado além do que você pretendeu é dano colateral e precisa aparecer aqui.
- **Visual:** contagem de linhas renderizadas por caixa alterada, mais diferença de pixel por slide. É o que pega transbordo, que nenhuma checagem de XML detecta.

Confirme também que o arquivo original manteve tamanho e data.

Reportar "corrigido" sem ter rodado essas três camadas é falso. O XML aceita mudança que a tela rejeita.

## 7. Se algo quebrou, volte e pergunte

Correção de texto muda o comprimento da string, e isso pode quebrar uma linha a mais e empurrar conteúdo para fora da caixa.

Quando a verificação acusar mudança visual ou estrutural, volte ao chat, diga exatamente qual item causou, o que mudou e em qual caixa, e pergunte se mantém ou reverte.

**Não compense por conta própria.** Reduzir fonte, aumentar a caixa ou reescrever a frase para caber são decisões do usuário, não suas. Reverter e registrar em "não corrigidos" costuma ser a troca certa quando o item é de prioridade baixa.

## 8. Gere a planilha

Monte antes um arquivo `achados.json` com os três blocos de linhas. O formato completo, com exemplo de cada campo, está no cabeçalho de `scripts/planilha.py`; as abas, as colunas e a tabela de motivos estão em `references/planilha.md`, para ler ao montar o JSON. Em `cor_cabecalho`, informe a cor principal da skill de marca do cliente, quando houver; sem skill de marca, o script usa um cinza neutro. Depois:

```bash
python "<pasta da skill>/scripts/planilha.py" --config achados.json \
  --saida "<pasta de outputs do projeto>/AAAA.MM.DD_Erros identificados Claude na V<N>_v1.1.xlsx"
```

O nome segue o padrão de versões do `CLAUDE.md`: uma revisão refeita sobre o mesmo deck sobe para `_v1.2`, sem sobrescrever a anterior.

Em projeto com a estrutura numerada (`estrutura-de-projeto`), a planilha vai para `06.Outputs`, na subpasta do ciclo quando houver. Projeto que ainda não segue a estrutura pode ter outra pasta de entregáveis: confira no `AGENTS.md` do projeto antes de rodar, em vez de supor o número.

O script recusa IDs repetidos e avisa quando um motivo sai da taxonomia, então trate esses avisos como erro seu, não como ruído.

A coluna `Corrigido` nasce vazia e só é preenchida depois da verificação, nunca pela intenção de corrigir. A aba `Padrões` é o ativo que sobrevive à revisão: atualize-a com o que foi apurado e com as exceções aceitas, para que a próxima revisão não levante os mesmos falsos positivos.

## Limitação da camada visual

A camada visual depende do LibreOffice (instalado; ver "Ambiente da máquina" no `CLAUDE.md`). Sem ele a verificação visual não roda, e isso precisa ser dito no relatório como limitação, não silenciado.
