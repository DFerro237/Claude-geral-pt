# Construção do .docx fora das primitivas

As primitivas de `scripts/doc.py` já resolvem o encanamento, e o código de cada solução está lá, comentado. Leia isto só quando precisar sair delas ou abrir o arquivo no Word por COM.

## Por que as primitivas são assim

Se escrever python-docx à mão, não desfaça estas escolhas:

- **Quebra de página** por `page_break_before` no título, nunca `add_page_break()`. O parágrafo extra da quebra tem altura e, perto do fim da página, gera página em branco que nenhuma inspeção de texto mostra.
- **Rodapé** montado só na primeira seção, e as demais com `is_linked_to_previous = True`; senão o texto se repete e a numeração se perde. Número de página é campo `PAGE`, não texto. Ferramenta que só lê o XML mostra o rodapé sem número, e isso não é erro.
- **Paisagem** exige trocar `orientation` e também `page_width` e `page_height`, porque a orientação é só rótulo. Volte para retrato com seção nova.
- **Largura útil** é medida por seção: o Word marca o fim de uma seção com `sectPr` no último parágrafo dela, e comparar tudo com a primeira seção acusa falso positivo em toda página deitada.
- **Fonte única** exige o atributo `eastAsia` no estilo `Normal` e em cada run criado à mão; sem ele, o Word troca a tipografia em trecho que classifica como não latino.
- **Tabela** com `autofit = False` e largura por célula (definir só na primeira linha não segura as demais), e `w:tblHeader` na primeira linha para repetir o cabeçalho entre páginas.

## Ambiente Windows e COM

Quando for abrir o arquivo pelo Word via COM para conferir ou exportar (veja também o guia de COM do Office em `~/.claude/guides/`, quando existir):

- **Um aplicativo Office por chamada.** Word e PowerPoint na mesma chamada estouram o tempo limite e deixam processo órfão segurando lock no arquivo, e a escrita seguinte falha com "está sendo usado por outro processo". Use `try/finally` com `Close()` e `Quit()` garantidos.
- **A exportação para PDF pode travar** por degradação da sessão do Word, e não por defeito do documento. Se travar, não insista: valide por outro caminho (abrir e ler a contagem de páginas, medir a geometria com o verificador) e **diga no relatório que a inspeção visual não foi feita**.
- **Escreva o `.py` com a ferramenta Write, não por heredoc no Bash.** O heredoc converte `\n` dentro de string Python em quebra de linha real e produz `SyntaxError: unterminated string literal`.
