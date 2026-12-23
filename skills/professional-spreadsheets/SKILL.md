---
name: professional-spreadsheets
description: >-
  Cria, atualiza, revisa ou audita planilha e modelo financeiro (valuation, DCF, projeção, fluxo de
  caixa, cap table, orçamento), preservando fórmulas, rastreabilidade, formatação e checks. Acione
  quando o pedido disser "monta um modelo", "revisa essa planilha", "faz o valuation em Excel",
  "atualiza a cap table", "confere as fórmulas" ou "joga esses números numa planilha", sempre que o
  entregável for .xlsx. Junto com a skill nativa xlsx, que recalcula e checa erros. Não serve para
  planilha com rotina própria de atualização (ver a skill dela) nem para slide
  (create-professional-presentations).
---

# Planilhas profissionais

Camada de convenções sobre a skill nativa `xlsx`, que traz as ferramentas, o recálculo (`recalc.py`) e a checagem de erros de fórmula. Precedência, versão e evidência seguem o `CLAUDE.md`; o workbook vigente e o template aplicável vêm antes desta skill.

## Preparar

- Identificar arquivo-base, fontes, destino e elementos que não devem ser alterados.
- Em edição, inspecionar valores, fórmulas, objetos e renderização antes de modificar, e preservar fórmulas, formatações, validações, conexões, proteções, gráficos e estruturas existentes.
- Fazer teste curto em cópia quando a alteração estrutural tiver risco elevado.

## Preservar lógica e referências

- Inserir linhas ou colunas inteiras dentro da estrutura quando isso preservar referências e blocos adjacentes.
- Não alterar períodos históricos fechados sem autorização e fonte: número já reportado pode estar citado em material que circulou.
- Comparar a lógica de pelo menos dois períodos ou blocos equivalentes antes de replicar fórmulas.
- Usar referências de célula em vez de repetir valores ou inserir números mágicos em fórmulas, com premissas e inputs em células identificadas.
- Usar referências absolutas, relativas e mistas de forma adequada.
- Preferir fórmulas simples e auditáveis; usar células auxiliares em cálculos complexos.
- Evitar referências circulares, funções voláteis e links externos sem necessidade; quando inevitáveis e autorizados, preservar rastreabilidade.
- Usar nomes de funções em inglês e preservar a sintaxe adotada pelo arquivo.
- Usar tratamento de erro somente para situações esperadas, nunca para ocultar inconsistências.

## Tratar fontes e inputs

- Confirmar moeda, unidade, escala, sinal, período e natureza do dado antes de preencher.
- Quando não houver dado confiável, deixar vazio; usar zero somente quando a fonte ou a lógica indicar zero, porque zero é uma afirmação e vazio é uma lacuna visível.
- Registrar fonte externa quando não estiver clara e for material.
- Em divergências materiais, apresentar valores, fontes e implicação antes de escolher.

Cores, quando o workbook não tiver convenção consolidada. É a convenção desta skill e prevalece sobre a da `xlsx` nativa, que usa verde para link entre abas e vermelho para link a outro arquivo:

- preto: fórmulas e referências internas;
- azul: inputs manuais e valores de fontes externas;
- verde: fórmulas com links externos autorizados;
- vermelho: checks, exceções e erros.

## Formatar

- Preservar o padrão existente. Aplicar defaults somente a células novas sem referência comparável.
- Armazenar números, percentuais, moedas e datas como valores tipados, não strings.
- Usar códigos de formato invariantes, como `#,##0`, `#,##0.00`, `0.0%` e `0.00%`.
- Exibir negativos entre parênteses em tabelas financeiras quando compatível com o arquivo, e zeros como `-` quando isso melhorar a leitura.
- Evitar células mescladas em bases, cálculos, filtros e tabelas.
- Usar títulos, unidades e rótulos que tornem o workbook autoexplicativo, sem excesso de cores, bordas e formatação condicional.

## Criar checks e auditar

- Auditar apenas áreas impactadas e dependências relevantes, salvo pedido de auditoria integral.
- Verificar referências, totais, consistência entre períodos, unidade, escala, moeda e sinal.
- Criar checks em modelos financeiros, reconciliações e alterações que afetem totais relevantes, discretos, completos, em itálico e vermelho.
- Esperar resultado zero. Quando apropriado, usar `ROUND(<check>,3)` para neutralizar ruído de precisão, sem ocultar divergências.
- Não tratar ausência de dados como check aprovado: check que dá zero porque as duas pontas estão vazias não conferiu nada.
- Validar ranges, séries, rótulos e eixos de gráficos impactados.

## Validar

- Para perguntas de leitura, não modificar nem exportar o workbook.
- Recalcular e checar erros de fórmula pela `xlsx`; renderizar e revisar visualmente as abas impactadas (clipping, quebras inadequadas, objetos quebrados, alterações fora do escopo).
- Exportar somente a versão final solicitada e informar limitações materiais.
