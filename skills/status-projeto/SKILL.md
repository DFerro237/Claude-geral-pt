---
name: status-projeto
description: >-
  Constrói ou atualiza o STATUS.md na raiz de um projeto da pasta de projetos (objetivo, situação,
  vigentes, decisões, pendências, próximo passo), para que outra sessão ou IA retome sem reler tudo.
  Acione quando o usuário disser "atualiza o status", "onde paramos", "faz o handoff", "deixa anotado
  para a próxima" ou "vou passar isso para o Codex", e também sem pedido: ao fechar bloco que mude
  vigente, decisão ou pendência, antes de passar o trabalho e ao abrir projeto complexo sem STATUS.
  Não serve para registrar aprendizado da sessão (retroalimentacao) nem para organizar as pastas do
  projeto (estrutura-de-projeto).
---

# Status do projeto

O `STATUS.md` é a primeira coisa que uma sessão nova lê num projeto. Ele responde, em menos de uma página: para que serve o projeto, em que ponto está, qual arquivo vale, o que já foi decidido e o que falta. Quem retoma o trabalho, seja outra sessão do Claude, o Codex, o Gemini ou o próprio usuário, não precisa reler o chat nem abrir a pasta inteira.

## Onde fica

Na raiz do projeto: `~/Projetos/<projeto>/STATUS.md`, ao lado do `AGENTS.md`. Um por projeto.

Área (pasta que agrupa vários trabalhos de um tema, como um funil de prospecção; ver `estrutura-de-projeto`) tem o próprio STATUS, com uma seção curta por frente. Trabalho dentro da área que virou projeto com estrutura própria tem o seu STATUS, e o da área só aponta para ele, para o mesmo estado não ser mantido em dois lugares.

## Modelo

```markdown
# Status: <nome do projeto>

Atualizado em AAAA-MM-DD por <Claude | Codex | Gemini | usuário>.

## Objetivo
<2 ou 3 linhas: o que o projeto entrega e para quem.>

## Situação
<Em andamento | Aguardando <o quê, de quem> | Encerrado em AAAA-MM-DD.>
- **Vigente:** `<caminho relativo do arquivo que vale hoje>` (e onde está no drive, se foi entregue).
- <o que mais importa saber do momento, em poucos itens>

## Decisões
- AAAA-MM-DD: <decisão do usuário ou do comitê, com a fonte quando houver>.

## Pendências e próximo passo
- <pendência: o que falta, de quem depende>
- **Próximo passo:** <a primeira coisa que a próxima sessão deve fazer>.

## Onde está cada coisa
- Fontes: `<pasta>`; base: `<pasta>`; scripts ou planos: `<pasta>`.
- Skills e rotinas usadas: `<skill>`.

## Projetos ligados
- `<projeto>`: <o que um entrega ao outro e qual versão o outro usa hoje>.

## Histórico
- AAAA-MM-DD: <marco, uma linha>.
```

Seções sem conteúdo saem, em vez de ficar com "nenhum". Projeto encerrado pode ficar só com Objetivo, Situação (com os arquivos finais e onde foram entregues), Decisões e Histórico; mover a pasta para o arquivo de projetos é passo da `estrutura-de-projeto`.

## Como escrever

- **Estado atual, não diário.** Ao atualizar, reescreva Situação e Pendências para o momento presente. O que deixou de valer some dali; se foi um marco, vira uma linha no Histórico. Um STATUS que cresce a cada sessão vira log, e log ninguém lê.
- **Curto.** Até cerca de 80 linhas. O Histórico guarda no máximo uns 10 marcos, o mais recente primeiro. Detalhe longo (plano, conciliação, lista de verificações) fica num arquivo próprio do projeto, e o STATUS só aponta para ele.
- **Detalhe fica no relatório.** Célula, linha de planilha ou conta de conciliação vai para o relatório da rodada ou o plano do projeto; o item da Situação diz o essencial em uma ou duas linhas e aponta para ele.
- **Projeto em ciclo** (rodada trimestral, fechamento mensal): a Situação descreve o ciclo aberto, que é a subpasta do ciclo dentro das pastas 04 a 06. Ao fechar, o ciclo vira uma linha no Histórico e as pendências que sobram passam para o próximo.
- **Caminhos, não descrições.** "Vigente: `06.Outputs\2026 3T\relatorio_trimestral_v1.4.pptx`" vale mais que "a última versão do relatório". Use caminho relativo à raiz do projeto.
- **Fato com lastro.** Escreva só o que está nos arquivos, na memória do projeto ou foi dito pelo usuário nesta conversa. O que você deduziu leva "(inferência)". O que não deu para saber vai para Pendências como "confirmar com o usuário: ...", em vez de ser preenchido por palpite.
- **Datas absolutas** (AAAA-MM-DD), porque "ontem" perde o sentido na sessão seguinte.
- **Sem segredos e sem copiar o chat.** Nada de token, senha ou dado pessoal sensível. Resuma a decisão, não a conversa.

## Quando atualizar

Quando atualizar e o cuidado de reler antes de editar estão no `AGENTS.md` da raiz dos projetos, quando existir (seção "Várias IAs no mesmo projeto"). Em resumo: uma vez por bloco de trabalho que mude vigente, decisão ou pendência, não a cada arquivo salvo; antes de passar o trabalho; e, com duas sessões ativas, cada uma atualiza só a parte dela.

## Como construir a primeira vez

1. Leia o `AGENTS.md` do projeto, o `00.Contexto_Claude\README.md` e, se houver, o `plano.md` e a memória do Claude do projeto.
2. Liste `06.Outputs` (em projeto com ciclo, a subpasta do ciclo mais recente; em projeto que ainda não segue a estrutura numerada, a pasta de entregáveis que o `AGENTS.md` dele indicar) e ache a maior versão de cada material pelo padrão vX.Y, ou pela exceção que o `AGENTS.md` do projeto declarar (um modelo que alimenta um relatório pode usar `_vNN`, por exemplo); ela é a candidata a vigente. Arquivo em `old\` ou em `99.Arquivo` não é vigente.
   - O nome diz qual arquivo vale, não o que ele contém. Para descrever uma versão vigente, leia o último registro dela: aba `Fontes`, nota do próprio arquivo ou relatório da rodada. Ficha de skill, STATUS anterior e memória podem estar defasados, porque ficha e STATUS antigos repetem decisão já substituída.
   - Se o projeto entrega para outro (um modelo que alimenta um relatório, por exemplo), registre o vínculo em "Projetos ligados".
3. Veja as datas dos arquivos para saber se o projeto está parado ou ativo, e se há entrega no drive.
4. Pasta grande demais para ler na sessão: mande um subagente com modelo econômico levantar versões, datas e arquivos de contexto, e escreva o STATUS você mesmo a partir do que ele trouxer.
5. Mostre o STATUS ao usuário quando ele tiver lacunas relevantes; caso contrário, grave e diga numa linha que gravou.
