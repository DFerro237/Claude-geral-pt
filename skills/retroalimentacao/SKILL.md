---
name: retroalimentacao
description: >-
  Fecha a sessão com o bloco de Challenges: acha os atritos que custaram tempo e podem se repetir,
  propõe onde cada aprendizado mora, com o texto pronto, aplica só o aprovado e registra em
  ~/.claude/challenges.md. Acione ao encerrar sessão com retrabalho, erro não óbvio ou correção do
  usuário, mesmo sem pedido, e quando ele disser "quais foram os challenges", "retroalimenta",
  "registra esse aprendizado", "isso não pode acontecer de novo" ou "revisa o registro de
  challenges". Não serve para o estado do projeto (status-projeto) nem para skill do zero
  (skill-creator).
---

# Retroalimentação

A regra está no `CLAUDE.md` global, em "Evolução e preservação". Esta skill é o procedimento.

O objetivo é que cada sessão deixe o ambiente um pouco mais inteligente: o atrito de hoje vira instrução, e a próxima sessão não paga de novo o mesmo custo. Quem decide o que entra é o usuário. Você encontra, propõe e registra.

## O que conta como challenge

Conta o atrito que **custou tempo real** e **pode plausivelmente voltar**. Os dois juntos. Exemplos:

- várias tentativas até achar o caminho que funciona, como uma API que recusa e um método alternativo que resolve;
- erro não óbvio ou mensagem de erro que aponta para o lugar errado;
- ferramenta que parecia ausente mas estava fora do PATH, ou o contrário;
- configuração, permissão ou codificação que falhou em silêncio;
- correção do usuário sobre estilo, formato ou critério, porque correção que se repete é a mais cara de todas;
- regra que já existia e não foi seguida. Aqui o aprendizado é por que ela não foi seguida, e não uma regra nova duplicada.

Não conta:

- falha pontual que não depende de nada seu, como uma queda de rede que passou na segunda tentativa;
- erro de digitação ou engano corrigido na hora, sem custo;
- preferência de uma tarefa só, que o usuário não pediu para valer sempre;
- o que já está registrado no destino certo e funcionou nesta sessão.

Sessão sem challenge não tem bloco. Escrever "Challenges: nenhum" em toda sessão vira ritual, e ritual é desperdício de token que ninguém lê.

## Antes de propor

1. **Procure no registro.** Leia `~/.claude/challenges.md` buscando pelas palavras do atrito. Se ele já apareceu, diga quantas vezes e o que foi decidido. Challenge que volta depois de recusado ou adiado merece prioridade maior, e você deve dizer isso.
2. **Procure no destino.** Antes de propor regra nova, confira se ela já existe no `CLAUDE.md`, na skill ou na memória. Se existe e não foi seguida, proponha deixá-la mais clara ou mais visível, e não uma segunda cópia. Duplicar instrução entre arquivos é o que o `CLAUDE.md` pede para evitar.

## Onde o aprendizado deve ficar

| O aprendizado é | Destino |
|---|---|
| sobre ferramenta, fluxo ou rotina que já tem skill | a própria skill |
| regra ampla, que vale em qualquer tarefa | `~/.claude/CLAUDE.md` |
| regra de um projeto só | o `CLAUDE.md` daquele projeto |
| fato sobre a máquina, um sistema, uma fonte de dados ou uma preferência do usuário | memória, no formato do sistema de memória |
| procedimento longo e de uso raro | guia em `~/.claude/guides/`, com uma linha no `CLAUDE.md` dizendo quando abrir |
| fluxo novo e recorrente que não tem skill | skill nova, montada com a skill-creator |
| custo baixo ou repetição improvável | nenhum lugar; só o registro |

O critério de fundo é o custo de carregar. O `CLAUDE.md` entra em toda sessão, então só recebe o que vale sempre. Skill e guia carregam sob demanda e podem ser mais longos.

## Como escrever a mudança proposta

O usuário decide em segundos se o texto já vier pronto. Para cada challenge, traga:

- **onde entra:** arquivo e seção, ou "linha nova depois de tal item";
- **o texto exato**, curto, no estilo do arquivo de destino;
- **o porquê dentro do próprio texto**, porque instrução com motivo é seguida com julgamento, e instrução sem motivo é seguida às cegas ou ignorada;
- **a forma geral**, não o caso: em vez de "o vídeo C3Sv... não carregou a transcrição", algo como "transcrição do YouTube no navegador interno: o painel vem vazio sem login; a legenda completa está na requisição `timedtext` que o player já fez".

Evite MAIÚSCULAS e "SEMPRE/NUNCA" sem explicação. Mudança numa skill preserva o resto da skill: muda só o trecho que o aprendizado alcança.

## Formato do bloco

No texto final da sessão, antes de "Preciso de você" e antes da caixa de próximo passo do app:

```
Challenges:
1. <título curto>. <o que aconteceu e quanto custou, em uma ou duas frases>.
   Destino: <arquivo e seção>. Texto proposto: "<texto>".
   <se já apareceu no registro: "3ª ocorrência; recusado em 02/10">
2. ...
```

No máximo uns cinco itens, do mais caro para o mais barato. Se houver mais, os menores vão só para o registro, e você diz quantos ficaram de fora.

A decisão segue a regra de perguntas do `CLAUDE.md`. Se os itens couberem no seletor, pergunte por ele quais aplicar, com a sua recomendação primeiro. Se a decisão precisar de contexto, pergunte em texto.

## Depois da resposta

- **Aplique só o que foi aprovado**, item por item. Leia o arquivo de destino antes de editar, porque o usuário pode tê-lo mudado.
- **Mudança no `CLAUDE.md`** segue a seção "Changelog" dele: registro no arquivo de changelog que ela indica e a versão anterior guardada onde ela manda. Regra geral alterada também vai para as cópias das outras IAs, como o `CLAUDE.md` pede em "Evolução e preservação".
- **Mudança relevante numa skill** passa pela skill-creator. Ajuste pequeno, como uma linha ou um exemplo, pode ser direto.
- **Memória** segue as regras do sistema de memória: um fato por arquivo e o ponteiro no `MEMORY.md`.
- **Registre todos os itens apresentados**, aprovados ou não, em `~/.claude/challenges.md`, com a decisão. O registro é o que permite notar repetição na próxima vez.

## Registro

Arquivo único: `~/.claude/challenges.md`. É um só porque boa parte dos atritos atravessa projetos, como drive, Office, codificação e conectores. Uma linha por challenge, na tabela do arquivo:

| Data | Projeto | Challenge | Destino proposto | Decisão |
|---|---|---|---|---|
| 2026-10-17 | Geral | LibreOffice parecia ausente: estava fora do PATH | `CLAUDE.md`, "O que já está instalado" | aplicado |

A decisão é `aplicado`, `recusado`, `adiado` ou `só registro`. Para revisar o registro a pedido do usuário, agrupe por tema e mostre o que se repete e o que ficou adiado.

## Execução desacompanhada

Em tarefa agendada ou rotina sem o usuário presente, não altere skill, `CLAUDE.md` nem memória. Escreva os challenges no arquivo de resultado da tarefa, no mesmo formato, para ele decidir depois. O guia `~/.claude/guides/tarefas-agendadas.md` explica por quê.
