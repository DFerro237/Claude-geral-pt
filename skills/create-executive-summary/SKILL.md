---
name: create-executive-summary
description: >-
  Cria ou revisa o slide de sumário executivo no estilo consultoria: síntese autossuficiente de
  contexto, conclusões, recomendação e decisão, com viés de finanças. Acione quando o pedido disser
  "faz o sumário executivo", "resumo executivo do deck", "executive summary", "slide de abertura que
  resuma tudo", "síntese para o conselho" ou "um slide só que eu possa mandar por e-mail", e sempre
  que um deck novo precisar de slide de síntese. Carrega create-professional-presentations; a marca
  vem da skill de marca do cliente, quando houver. Não serve para o deck inteiro
  (create-professional-presentations).
disable-model-invocation: true
---

# Sumário executivo

Especialização de `create-professional-presentations` para o slide de síntese. Carregue-a primeiro, e a `pptx` para construção e QA: pirâmide, títulos-ação, escrita, exibits, finanças e design estão lá. Esta skill acrescenta só o que é próprio do sumário executivo.

O sumário é o slide que um executivo lê se ler um só. Ele condensa a história inteira do deck: onde estamos, o que muda, o que isso implica e o que se decide, de forma que se sustente sozinho, sem a fala.

## O que é próprio do sumário

- **Densidade calibrada:** é o slide mais denso do deck por definição, mas ainda organizado em blocos com função clara. Sintetizar não é listar tudo; é escolher o indispensável.
- **Mensagem no topo:** abra pela conclusão ou pela pergunta executiva respondida, salvo ordem pedida pelo usuário.
- **Uma sequência de leitura só:** o olho percorre um caminho inequívoco. Separe contexto, evidência e números, implicação, recomendação e próximos passos sem repetir a mesma frase entre eles.
- **Recomendação destacada uma vez**, quando existir, e alternativas com títulos orientados à decisão, comparando só dimensões equivalentes.
- **Confidencialidade:** o sumário é o slide que mais circula sozinho, por e-mail e encaminhado. Confirme as restrições de conteúdo antes de escrever e não ponha nele número não aprovado, alvo de M&A ou dado confidencial que o deck trata com cuidado.
- **Quantidade:** sem número definido, comece com um slide e amplie só quando a clareza exigir, sem impor teto de um ou dois slides sem pedido ou restrição real.

## Validar

Aplique os testes da skill geral e o QA da `pptx`. Além disso: em leitura rápida, tema, mensagem e encaminhamento saltam à vista; cada bloco tem função inequívoca; a recomendação está sustentada ou corretamente ausente; o slide funciona sem fala quando enviado por e-mail; e a quantidade e o layout pedidos foram respeitados.
