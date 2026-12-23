---
name: analytical-documents
description: >-
  Cria, revisa ou atualiza documento analítico em Word (parecer, memorando, nota técnica, due
  diligence, análise jurídica ou societária), com citação da fonte e lista de lacunas. Acione quando
  o pedido disser "faz um parecer sobre", "escreve um memorando", "nota técnica em Word", "relatório
  de diligência", "escreve isso num documento" ou "preciso de algo por escrito para o time decidir",
  mesmo sem a palavra Word. Junto com a skill nativa docx, que cuida do QA. Não serve para documento
  que tem skill própria de formato (pauta, ata de comitê) nem para slides
  (create-professional-presentations).
---

# Documentos analíticos

Esta skill define o padrão editorial do documento escrito e traz as primitivas para construí-lo, em `scripts/doc.py`. Da skill nativa `docx`, use só o QA e a renderização em imagem: ela constrói com docx-js, e aqui a construção é em python-docx, pelas primitivas.

O padrão-alvo é o **documento de análise**: alguém precisa entender uma situação a fundo, decidir sobre ela e conseguir voltar depois para conferir de onde veio cada afirmação.

## Precedência

O pedido explícito do usuário prevalece sobre esta skill: extensão, ordem, seções, densidade e formato definidos por ele são para respeitar. Trate o que vem abaixo como repertório, não como fôrma. Evidência, lacunas e versionamento seguem o `CLAUDE.md` ("Direcionamento e evidência" e "Versionamento dos outputs"); aqui fica só o que é próprio do documento.

## Documento ou deck

Documento quando o raciocínio depende de encadeamento e de citação literal: o que um contrato diz exatamente, uma sequência de fatos com datas, uma cadeia de "se isso, então aquilo". Deck quando a mensagem se defende em blocos independentes e há reunião. Quando o pedido mencionar os dois, faça o documento primeiro, porque é nele que a análise fecha e o deck sai melhor de um documento pronto.

## Preparar

- Identifique quem vai ler, que decisão está em jogo, e se o material vai circular ou é leitura interna. Documento que circula precisa de mais cuidado com o que é confidencial.
- Levante as fontes antes de escrever e saiba o que cada uma é: documento assinado, minuta, registro público, planilha de trabalho, material recebido de terceiro. Descobrir isso no meio da redação faz reescrever.

## Anatomia

Ajuste ao caso; não são seções obrigatórias.

1. **Sumário executivo**, com as conclusões e o que decorre delas. Quem ler só isso precisa sair sabendo a resposta.
2. **Objeto e método**: o que foi perguntado, o que foi examinado e o que ficou de fora. Delimitar o que não foi examinado protege quem lê de supor cobertura que não houve.
3. **Fatos apurados**, em ordem que ajude o entendimento, normalmente cronológica.
4. **Análise**, seção por seção, cada uma com a citação que a sustenta.
5. **Riscos ou pontos de atenção**, com gravidade e o que fazer a respeito.
6. **Lacunas**, ao final: o que faltou, o que permitiria concluir e onde provavelmente está.
7. **Anexo de fontes**, com o que é cada documento e sua data.

Numere as seções. Documento analítico é feito para ser referenciado em conversa e em e-mail, e "seção 4.2" resolve o que "aquela parte do meio" não resolve.

## Citar e explicar

Toda vez que uma conclusão depender do texto de um documento, cite o trecho literal, diga de que documento saiu e, logo abaixo, explique em linguagem comum o que ele quer dizer. Duas linhas bastam. Quem lê o relatório em geral não abriu os contratos e não tem obrigação de decifrar redação jurídica, contábil ou técnica; sem a tradução, a citação vira enfeite e o leitor passa a confiar na conclusão sem ter como conferi-la. As primitivas `citacao` e `explica` fazem esse par.

## Escrever e calibrar

- Frase simples e direta. Análise complexa não pede escrita complexa; pede organização.
- Um assunto por parágrafo, com a afirmação principal na primeira frase.
- Número sempre com unidade, escala e data de referência explícitas.
- Negrito só em número decisivo e em termo que orienta a leitura.
- Tabela quando os dados forem comparáveis entre si; texto corrido quando a relação entre eles for o argumento.
- Diagrama largo vai em seção paisagem, e o documento volta para retrato depois.
- Nota técnica de duas páginas e parecer de vinte e cinco são o mesmo ofício. Em documento curto, funda seções, mas a identificação da fonte e a declaração do que faltou não somem em nenhum tamanho. Se caberia num e-mail e o usuário não pediu documento, diga isso em vez de produzir um arquivo.

## Construir

Use as primitivas de `scripts/doc.py`: títulos numerados, citação com fonte e autoridade, "o que isso quer dizer", tabela com cabeçalho repetido, seções paisagem e retrato, rodapé com numeração em campo. O cabeçalho do script mostra o uso. Elas já resolvem os defeitos que custaram tempo antes (página em branco, rodapé repetido, tabela mais larga que a página, fonte trocada em trecho não latino). São primitivas, não um modelo fechado: a anatomia é decisão de cada trabalho.

Leia `references/construcao-docx.md` só se precisar sair das primitivas ou abrir o arquivo no Word por COM.

## Validar

- Rode o verificador, que mede toda tabela e toda imagem contra a largura útil da seção em que estão. Objeto que estoura a página é o defeito que a leitura do texto extraído nunca mostra.

  ```bash
  python "<pasta desta skill>/scripts/doc.py" --verificar "caminho/do/documento.docx"
  ```

- Rode o validador da `docx` nativa (`python scripts/office/validate.py documento.docx`). Ele acusa boa parte do que faz o Word pedir reparo ao abrir, defeito que a renderização pelo LibreOffice não mostra.
- Renderize pelo caminho da `docx` nativa (PDF e `pdftoppm`) e olhe as páginas: contagem esperada, nenhuma página em branco entre seções, rodapé sem repetição. Quando a exportação não estiver disponível, diga que a inspeção visual não foi feita e o que a substituiu.
- Percorra as conclusões e confirme que cada uma tem citação ou fonte identificada atrás. Em análise não trivial, acione o agente `conferente-de-fatos`, que faz isso com contexto novo.
