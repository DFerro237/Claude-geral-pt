---
name: estrutura-de-projeto
description: >-
  Ensina e aplica a estrutura de pastas numeradas (00 a 06 e 99) para projeto complexo na pasta de
  projetos do usuário (~/Projetos): cria projeto novo, importa a estrutura num projeto que cresceu,
  organiza ciclos de trabalho recorrente (trimestre, mês, reunião), decide onde guardar template,
  referência e base compartilhada, e encerra projeto movendo para ~/Projetos/_Arquivo. Acione quando
  o usuário disser "cria um projeto novo", "importa a estrutura da pasta padrão", "organiza esse
  projeto", "onde guardo isso", "começou o relatório do trimestre, como organizo", "esse template
  serve para vários projetos" ou "esse projeto acabou, arquiva", mesmo sem citar a skill. Não serve
  para trazer projeto de fora (migrar-projeto), para versão de arquivo (versoes-e-pastas) nem para o
  STATUS.md (status-projeto).
---

# Estrutura de projeto

Projetos ficam em `~/Projetos/<projeto>`, na pasta do usuário, fora de pasta sincronizada. Esta skill diz como organizar o que fica dentro deles. Ela não traz arquivo de modelo: cria as pastas e os READMEs a partir deste texto e de `references/readmes.md`, e por isso funciona em qualquer máquina.

## Quando usar a estrutura

A estrutura existe para projeto **complexo**: várias fontes, versões de entregável, várias sessões ou várias IAs, ou trabalho que se repete. Projeto simples (um entregável, poucas fontes, uma ou duas sessões) é uma pasta com os arquivos, sem pastas numeradas. Forçar a estrutura num projeto simples cria oito pastas vazias para três arquivos.

Na dúvida, proponha ao usuário e espere o aceite. Projeto que cresce recebe a estrutura depois (ver "Importar a estrutura").

## As pastas

Quem adota a estrutura tem **todas** as pastas, sempre com o **mesmo número e o mesmo nome**, mesmo vazias. O usuário fala "joga na 4" ou "a versão está na 6" e isso só funciona se a 4 e a 6 forem as mesmas em todo projeto. Os números também dão a ordem em que a pasta aparece no explorador. Não renumere, não renomeie e não omita pasta por estar vazia.

| Pasta | O que entra | Autoridade |
|---|---|---|
| `00.Contexto_Claude` | contexto **deste** projeto: pedido, escopo, ficha, desenho, plano. O nome é histórico e vale para qualquer IA | orienta; fato atual se confirma na fonte |
| `01.Prompts_e_Rotinas` | prompts e rotinas que só este projeto usa e que nenhuma skill cobre (ex.: prompts das etapas de uma varredura) | instrução do projeto, quando citada |
| `02.Templates_oficiais` | template exclusivo deste projeto | normativo sobre forma |
| `03.Referências_de_Padrão` | materiais já feitos que mostram o padrão (edições anteriores, exemplos) | descritivo, nunca fonte de fato |
| `04.Materiais_e_Fontes` | fontes e evidências da tarefa | fonte principal; preservar |
| `05.Base_de_Trabalho` | arquivo-base a ser atualizado (versão vigente a partir da qual sai a nova) | preservar; a derivada vai para a 06 |
| `06.Outputs` | entregáveis, com versões (`versoes-e-pastas`) | não é fonte de tarefa nova sem confirmar vigência |
| `99.Arquivo` | o que saiu de circulação por inteiro | histórico; não editar |

Na raiz: `AGENTS.md` (regras do projeto, para qualquer IA), `CLAUDE.md` (começa com `@AGENTS.md` e só acrescenta o que é do Claude), `STATUS.md` (skill `status-projeto`), `.gitignore` com `work/`, e `git init`. Temporário e rascunho vão em `work/<ia>/<tarefa>`, nunca em pasta numerada.

O texto de cada README está em `references/readmes.md`. Leia na hora de criar as pastas.

## Onde mora cada coisa

A regra é guardar no lugar mais estreito que atende quem usa, e nunca copiar entre projetos.

| Quem usa | Onde fica |
|---|---|
| só este projeto | no projeto (pasta 00, 01, 02 ou 03) |
| vários projetos do mesmo cliente (contexto, tese, cadastro, template de marca, referência compartilhada) | na base do cliente, um projeto próprio como `~/Projetos/Base <Cliente>`, com a mesma numeração |
| qualquer trabalho, de qualquer cliente | `~/Projetos/_Modelos`, com um README que explica cada item |

Material de um cliente vale só para trabalho daquele cliente: template, tese e contexto de um não entram em projeto de outro.

Quando o projeto precisa de algo compartilhado, o README da pasta aponta para onde está ("o contexto do cliente está em `~/Projetos/Base <Cliente>/00.Contexto_Claude`"). Não copie: a cópia envelhece em silêncio, e cada projeto passa a ter uma versão diferente do mesmo fato. Algo nasce no projeto e sobe para a base do cliente ou para `_Modelos` quando um segundo projeto precisar dele.

## Área e projeto

Algumas pastas de `~/Projetos` são **áreas**, não projetos: agrupam muitos trabalhos de um tema (portfólio de empresas, funil de prospecção). A área tem pastas por tema (uma por empresa, uma por evento) e o próprio `AGENTS.md` e `STATUS.md`. Cada trabalho dentro dela que gera entrega é um projeto, e é ele que recebe a estrutura numerada, se for complexo.

## Trabalho recorrente

Projeto que se repete (relatório trimestral, reunião mensal de comitê, pauta semanal) tem **uma** estrutura, e o ciclo vira subpasta dentro das pastas que mudam a cada ciclo:

```
Relatório trimestral\
  03.Referências_de_Padrão\           <- uma só, vale para todos os ciclos
  04.Materiais_e_Fontes\2026 3T\
  05.Base_de_Trabalho\2026 3T\
  06.Outputs\2026 3T\
```

Nome do ciclo: `AAAA NT` para trimestre (`2026 3T`), `AAAA.MM` para mês ou reunião mensal (`2026.11`), `AAAA.MM.DD` para semanal. As pastas 00 a 03 ficam fora do ciclo: o padrão e as edições anteriores servem a todos. Não crie a estrutura inteira de novo para cada ciclo; isso repete as pastas 00 a 03 e espalha cópias do padrão.

## Usos

### Projeto novo

1. Confirme que é complexo (ou que o usuário pediu a estrutura).
2. Crie `~/Projetos/<nome>` com as pastas da tabela e um README em cada uma.
3. Escreva o `AGENTS.md` com o objetivo do projeto e o que é específico dele (fontes, destino no drive, cliente); `CLAUDE.md` com `@AGENTS.md`; `STATUS.md` pela skill `status-projeto`; `.gitignore` com `work/`; `git init`.
4. Se o projeto é de um cliente com base própria, aponte no `AGENTS.md` e nos READMEs para a base, sem copiar.

### Importar a estrutura

Para projeto que existe e cresceu: crie só as pastas e READMEs que faltam. Não mova, não renomeie e não sobrescreva o que já existe sem mostrar a lista ao usuário e ter o ok. Arquivo solto na raiz ou em pasta fora do padrão entra numa proposta de destino ("`fonte.xlsx` para a 04"), aprovada antes de mover.

### Onde guardo isto

Responda com a pasta (número e nome) e o motivo em uma linha, pela tabela das pastas e pela de "Onde mora cada coisa". Recebido de terceiros vai para a 04, na subpasta do ciclo quando houver; a data-base do arquivo decide o ciclo (`versoes-e-pastas`).

### Encerrar projeto

Projeto finalizado ao qual não se volta: feche o `STATUS.md` (situação "encerrado", data, onde está a entrega final) e mova a pasta inteira, com o git, para `~/Projetos/_Arquivo`, com o ok do usuário. `_Arquivo` guarda projetos inteiros e precisa continuar no backup; não confunda com a `99.Arquivo` de dentro de um projeto, que guarda só o que saiu de circulação dentro dele. Trabalho encerrado dentro de uma área fica na área.
