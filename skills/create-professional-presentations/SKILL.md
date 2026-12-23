---
name: create-professional-presentations
description: >-
  Cria, revisa ou edita deck no estilo relatório de consultoria (títulos-ação, texto estruturado,
  exibits com fonte), com viés de finanças, para qualquer cliente. Acione quando o pedido disser
  "monta um deck", "faz os slides", "apresentação para o conselho", "one-pager", "revisa o argumento
  desse deck" ou "transforma essa análise em apresentação", mesmo sem a palavra PowerPoint. Junto com
  a skill nativa pptx, que constrói e valida o arquivo. Deck de processo com skill própria (comitê,
  relatório) usa as duas. Não serve para ata nem para o pente fino de padrão e digitação
  (review-presentations).
---

# Apresentações profissionais (estilo consultoria)

Esta skill define o padrão editorial e de raciocínio das apresentações. As ferramentas, a geração do arquivo e o QA técnico ficam na skill nativa `pptx`. Carregue as duas: esta para *o que* dizer e como estruturar, a `pptx` para *como construir* o `.pptx` e validá-lo. Sumário executivo tem camada própria (`create-executive-summary`). Esta skill é neutra: marca, cor e layout de cliente ficam na skill de marca dele, carregada só quando o material for desse cliente.

O padrão-alvo é o **relatório de consultoria**: slides que sustentam uma decisão e funcionam sozinhos, com texto substancial e estruturado, não um deck minimalista de palavras soltas. Densidade não é defeito aqui; desorganização é.

## Precedência

O pedido explícito do usuário prevalece sobre esta skill: quantidade de slides, ordem, fonte, conteúdo, densidade e layout definidos por ele são para respeitar. A precedência geral e o versionamento seguem o `CLAUDE.md`.

## Preparar

- Identifique público, finalidade, decisão ou entendimento esperado, mensagem central e forma de distribuição (comitê ao vivo, conselho, envio por e-mail, documento de trabalho para leitura interna).
- O material de leitura interna é um registro à parte: ninguém vai apresentá-lo, então densidade e completude valem mais que acabamento. O que **não** afrouxa é a disciplina de fonte, porque documento interno costuma virar base de decisão depois.
- Ao editar, inspecione o deck inteiro e trate-o como principal referência de linguagem, hierarquia, tipografia, paleta, grid e elementos fixos. Use `scripts/slide_text.py` (texto por slide) e `scripts/thumbnail.py` (grade de miniaturas) da skill `pptx` para mapear o que já existe.
- Consulte os contextos, fontes e READMEs aplicáveis do projeto antes de escrever.
- Templates são referência de forma, nunca fonte factual.

## Construir o raciocínio (pirâmide)

- Formule a **ideia governante**: "Ao final, [público] deve [decidir/entender/fazer] porque [mensagem central]". Todo o deck serve a ela.
- Dê a cada slide **um título-ação**, uma frase que afirma a conclusão do slide, não o assunto. Prefira "Margem cai 3 p.p. em 2025 puxada por custo de matéria-prima" a "Análise de margem". Lidos em sequência, os títulos contam a história.
- Dentro do slide, sustente o título com evidência agrupada de forma MECE: 2 a 4 blocos, cada um com função clara (contexto, causa, implicação, ação).
- Escolha a sequência do deck conforme o caso: situação → complicação → pergunta → resposta; contexto → alternativas → recomendação → decisão; ou conclusão → evidências → implicações → próximos passos.
- Não force recomendação em material informativo, nem crie alternativas artificiais para preencher.

## Escrever no padrão consultoria

- Prefira frases completas e afirmações sustentadas por fonte a fragmentos telegráficos, porque o slide precisa se defender sozinho quando enviado sem fala.
- Cada bullet ou bloco termina no "e daí?": fato e implicação, não só o dado.
- Hierarquia: título-ação; se útil, um subtítulo de uma linha; corpo estruturado; e sempre a fonte do dado no rodapé do slide ou do exibit. Não repita a mesma frase em título, subtítulo e corpo.
- Negrito só em números decisivos e em termos que orientam a leitura.
- Antes de diminuir a fonte para caber, reorganize, agrupe ou quebre em outro slide. Corpo abaixo de ~12 pt em geral indica que o slide pede divisão.

## Exibits e finanças

- Todo dado quantitativo relevante vira exibit (tabela, gráfico ou callout), não texto corrido. Cada exibit tem título próprio que afirma a leitura e a fonte.
- Escolha o gráfico pela mensagem: barras para comparação, linha para tendência, waterfall para pontes (receita, margem, valuation), tabela para precisão e sensibilidade, stacked para composição. Mantenha gráficos nativos e editáveis.
- Em conteúdo financeiro, cuide de moeda, unidade e escala explícitas (R$ mil, R$ mm, %); negativos entre parênteses; casas decimais consistentes; e rótulos que deixem claro o período e a base. Grafe termo em inglês ou latim em itálico (*runway*, *churn*, *breakeven*, *pro rata*), e mantenha em redondo as siglas (EBITDA, CAPEX, LTM) e os nomes próprios. Palavra já naturalizada no português financeiro, como tranche, fica em redondo. Na dúvida, escolha uma forma e repita no deck inteiro.
- Para métricas-âncora, um callout de número grande (KPI) com rótulo curto comunica mais que uma frase.
- Diagrama, organograma societário, fluxo de processo e linha do tempo obedecem a uma regra que os gráficos não têm: **uma direção de leitura só**. Escolha o sentido (de cima para baixo, ou da esquerda para a direita) e mantenha todos os conectores nele. Um conector que volta obriga o leitor a refazer o caminho e é o defeito que mais destrói a legibilidade desse tipo de exibit. Quando uma relação parecer exigir retorno, em geral a hierarquia é que está montada ao contrário. Uma caixa por entidade, e o valor da relação (percentual, prazo, volume) escrito sobre o próprio conector, não solto no espaço.

## Projetar

Da lista "Avoid" da `pptx` valem os itens de acabamento: título na mesma posição entre slides do mesmo tipo, rótulos de gráfico uniformes, contraste, texto que não transborda, nada de linha sob o título nem faixa decorativa. Não valem a exigência de elemento visual em todo slide, a regra contra slide só de texto nem a paleta "bold" escolhida pelo tema: o slide de consultoria acomoda mais texto por unidade, e a cor vem do deck vigente ou da skill de marca. Os tamanhos de fonte também vêm do deck vigente ou da skill de marca, não da tabela de tipografia da `pptx`. Acrescente:

- **Sem deck vigente, template ou marca do material, use o padrão neutro:** fundo branco, texto `#262626`, azul-marinho `#1F3864` como cor principal, azul `#2E74B5` de apoio, cinzas `#D9D9D9` e `#F2F2F2`, Calibri. Não improvise paleta pelo tema nem aproveite cor ou layout de deck de outro cliente: o leitor associa a cor à marca, e o material sai parecendo ser de quem não é.
- Um tom por função (texto, título, fio, fundo de card), reutilizado, sem variante próxima de uma cor já usada. Havendo template oficial, tire dele os valores exatos.
- Um exibit ou foco dominante por slide, salvo quando a mensagem for uma comparação equilibrada.
- Cartões, faixas e molduras só quando separam dimensões distintas, não como decoração.
- Ícones e imagens só com função informativa.
- Preserve logos, rodapés, numeração e placeholders válidos do deck. Mantenha texto, formas, tabelas e gráficos editáveis; não rasterize slides para simular aderência visual.
- Altere apenas os slides e objetos no escopo. Não copie fatos, datas ou premissas de templates.

## Validar

- Confirme todos os requisitos explícitos (quantidade, ordem, composição).
- Rode primeiro a checagem geométrica: `python "<pasta desta skill>/scripts/checar.py" "caminho/do/deck.pptx"`. Ela acusa sobreposição e elemento fora da margem em segundos, e rodá-la antes economiza a inspeção visual de slides que ainda vão mudar.
- Rode o QA da `pptx`: `scripts/slide_text.py` para o conteúdo, `scripts/office/validate.py` para o arquivo, e a conversão em imagens para inspecionar em tamanho integral todos os slides alterados. A inspeção visual continua necessária, porque vê o que a geometria não vê: texto que transborda dentro da própria caixa, contraste ruim, hierarquia confusa.
- Teste de leitura por títulos e de leitura autônoma: os títulos-ação contam a história sozinhos, e o slide se explica sem apresentação oral.
- Compare com o arquivo-base e confirme ausência de alterações fora do escopo.
