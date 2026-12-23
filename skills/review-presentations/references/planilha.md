# Planilha de erros

Leia ao montar o `achados.json`. O formato de cada campo está no cabeçalho de `scripts/planilha.py`.

## Abas

Três abas, no formato que o projeto já usa:

| Aba | Colunas |
|---|---|
| `Erros V<N>` | ID, Slide, Categoria, Item, Está, Deveria ser, Prioridade, Corrigido, Observação |
| `Não corrigidos` | ID, Slide, Categoria, Item, Prioridade, Motivo, Detalhe |
| `Padrões` | Dimensão, Elemento, Padrão, Observação |

`Corrigido` registra em qual versão do deck a correção entrou, como `Sim (<nome da versão corrigida>)`.

## Motivo, na aba de não corrigidos

Traduz o que aconteceu com o item depois da conversa do passo 4:

| Situação | Motivo |
|---|---|
| Marcado como dúvida e não resolvido | Dúvida |
| Usuário mandou não corrigir | Decisão do usuário |
| Corrigido, mas revertido por quebrar layout | Desconfigura layout/design |
| Investigado e não era erro | Não é erro (reclassificado) |
| Depende de informação que ninguém tem ainda | Decisão pendente |
| Correção possível, mas com risco desproporcional | Risco alto / benefício baixo |

Inclua na aba `Padrões` as reclassificações, para a próxima revisão não levantar o mesmo falso positivo.
