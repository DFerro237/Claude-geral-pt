# Armadilhas da revisão de PowerPoint

Falsos positivos e erros de método que já custaram retrabalho numa revisão real. Consulte antes de registrar achado, principalmente nas dimensões de fonte, sobrescrito e posição.

## Falsos positivos que parecem erro grave

### Arial no meio de um deck todo em Calibri

Uma varredura por `typeface="Arial"` acusou 7 ocorrências. Nenhuma era erro: todas eram `<a:buFont typeface="Arial"/>`, a fonte do **glifo do marcador de lista**, não do texto. Usar Arial para bullet é prática padrão do PowerPoint e é invisível.

As ocorrências no tema também não contam: são fallback por script, para árabe, armênio e vietnamita.

**Verifique o contexto do atributo.** Só `<a:latin>` dentro de `<a:rPr>` de um run define a fonte do texto.

### Marcador de nota que parece não estar sobrescrito

A extração de texto devolveu `R$ 500 mil1` e `prazo de carência2`, sugerindo marcador de nota sem sobrescrito. Estava errado: os dígitos eram runs próprios com `baseline="30000"`, ou seja, sobrescritos de verdade. A concatenação dos runs é que produzia a aparência de erro.

**Sobrescrito em OOXML é atributo, não caractere.** Um deck pode usar dois mecanismos ao mesmo tempo, `baseline` em alguns slides e os caracteres `¹²³` em outros. Ambos renderizam igual, então não é erro visível, no máximo observação de higiene.

### Parênteses "desbalanceados" em nota de rodapé

Notas numeradas começam com `1)`, `2)`, `i)`. Um teste de balanceamento acusa todas. Não são erro, é notação.

### Ponto final "ausente" antes de maiúscula

Nome próprio no meio da frase, como `Alfa Capital`, `Casa do Exemplo` ou `ExemploTech`, dispara qualquer heurística ingênua de fim de frase.

### Achado que atravessa fronteira de forma

Concatenar o texto de um slide inteiro antes de aplicar regex cria trechos que não existem, como `visão geral do mercadoFonte:`, junção do título de uma forma com o começo de outra.

**Rode as buscas por parágrafo**, não sobre o texto concatenado do slide.

## Erros de método

### Nunca substitua string direto no XML

O texto do PowerPoint vive fragmentado em runs por motivo de formatação. Casos reais encontrados: `foodservice` partido em `food` e `service`; `Anexo III` partido em `Anexo II` e `I`; `sensibilidade` partido em `s` e `ensibilidade`.

Substituição direta erra nesses casos e pode destruir formatação. Use os helpers de `scripts/editar.py`, que trabalham no nível do parágrafo, mapeiam a posição em cada run e preservam as propriedades.

### Busca de espaço duplo feita à mão

O `inspecionar.py` já cobre os três erros de método. Se buscar por fora do script, repita os cuidados: espaço duplo quase sempre vem depois de pontuação (não exija `\w` dos dois lados); o espaço inquebrável (`U+00A0`, `U+2007`, `U+202F`) escapa da busca literal por `" "`; e a saída precisa marcar cada espaço, porque no terminal ele não se enxerga.

### Antes de assumir que você quebrou algo, olhe o original

Uma renderização mostrou `Anexo IV – Pr` quebrado no meio da palavra, com texto vazando para fora do card. Parecia estrago da correção. Não era: o original renderizava idêntico.

**Compare sempre contra o original renderizado**, não contra a sua expectativa. E confira a estrutura de runs dos dois: se for igual, o problema é anterior a você.

### Dois caracteres bastam para estourar uma caixa

Trocar `R$ 1 milhão` por `R$ 1,0 milhão` acrescentou 2 caracteres, quebrou uma linha a mais e empurrou a última frase para fora da borda do card.

Caixa com `spAutoFit` cresce e acomoda. Caixa **sem** autofit deixa o texto transbordar em silêncio. Verifique o modo de ajuste das caixas que você alterou, e priorize a checagem visual nelas.

### A contagem "dentro da caixa" não mede transbordo sozinha

Ao recortar a região de uma caixa para contar linhas, é preciso estender o recorte abaixo da borda, senão o texto que vazou não aparece. O efeito colateral é capturar linhas de formas vizinhas.

**O sinal confiável é a comparação antes contra depois**, não a razão entre linhas dentro e fora.

## Limites das ferramentas

### LibreOffice não é PowerPoint

A renderização serve muito bem para pegar transbordo grosseiro, como uma frase saindo do card. Mas ele quebra linha de forma um pouco diferente, então um caso limítrofe pode se comportar de outro jeito no PowerPoint.

Diga isso no relatório. É limitação real e o usuário precisa saber que a conferência final é dele.

## Classificação

### Divergência de número entre slides é erro factual

O mesmo valor citado como `R$ 250 mil` num slide e `R$ 249 mil` em outros dois não é questão de estilo. Trate com prioridade alta, e procure aritmética no próprio deck que resolva qual está certo. Num caso assim, a frase seguinte trazia `R$ 400 mil`, e `249 + 151 = 400` fechou a questão.

### Diferença estrutural entre blocos não é desalinhamento

Anexos I e II com linha descritiva em uma posição e Anexos III e IV em outra é escolha de estrutura, não erro de alinhamento. Registre como dúvida e explique os dois formatos, em vez de propor uniformizar.

### Sequência de espaços pode ser layout, não typo

Três usos propositais que aparecem em deck:

- **pseudo-coluna**, do tipo `Receita      R$ 1,2 mi` repetido em várias linhas da mesma caixa;
- **quebra de linha manual**, um bloco de espaços empurrando a palavra seguinte para a linha de baixo;
- **recuo** no começo de uma continuação.

O script já separa os casos: identifica a pseudo-coluna pelo **fim** da sequência alinhado entre linhas (rótulos de tamanhos diferentes começam em colunas diferentes) e manda para dúvida toda sequência de 4 espaços ou mais. Até 3 espaços em prosa, sem linhas alinhadas, é typo.

O default é dúvida. Perguntar custa uma mensagem, desmontar layout aprovado custa refazer trabalho.

### Slide congelado é congelado

Quando o usuário disser que um slide não deve ser tocado, isso vale para alinhamento, tamanho e posição, inclusive quando você tiver certeza de que está fora do grid. Correção de texto nesse slide continua valendo, mas atenção redobrada ao transbordo, porque você não pode compensar mexendo na caixa.
