---
name: versoes-e-pastas
description: >-
  Aplica o padrão de versões vX.Y (mudança pequena, grande ou nova finalidade, anterior para old),
  reorganiza com cautela pastas que já existem, inclusive no drive, e escolhe a pasta de período de
  arquivo recebido pela data-base. Acione sempre que for gravar versão nova de um entregável, mesmo
  sem pedido explícito, e quando o usuário disser "salva uma versão nova", "faz uma versão para o
  fulano", "organiza essa pasta", "a pasta está bagunçada" ou "onde salvo esse anexo". Não serve para
  arquivo cuja convenção de nome o projeto declara à parte nem para criar ou importar a estrutura
  numerada de um projeto (estrutura-de-projeto).
---

# Versões e pastas

A regra de nome e o que acontece com a versão anterior (pequena vai para `old/`, grande pergunta, nova finalidade convive, mesmo número entre formatos, linha de entrega) estão no `CLAUDE.md` global, seção "Versionamento dos outputs", e não se repetem aqui.
Esta skill cobre o que a regra não cobre: como classificar a mudança, como aplicar a regra no dia a
dia e como reorganizar uma pasta que já existe sem quebrar nada.

O script `scripts/versoes.py` só lê. Ele calcula o próximo nome e inventaria pastas, mas nunca move,
renomeia nem apaga. Quem move é você, depois da regra ou da aprovação do usuário.

```bash
python "<pasta da skill>/scripts/versoes.py" proxima "<arquivo vigente>" pequena|grande
python "<pasta da skill>/scripts/versoes.py" inventario "<pasta>" [--recursivo] [--sem-hash]
```

## Qual modo

| | Modo A: versionar | Modo B: reorganizar | Modo C: arquivar o que chega |
|---|---|---|---|
| Quando | Você acabou de gerar versão nova de um output seu | O usuário pediu para organizar uma pasta que já existe, do projeto ou do drive | Você vai gravar um arquivo recebido de fora (anexo de e-mail, material de terceiros) numa pasta que recebe arquivos com frequência |
| Autonomia | Aplica a regra. Versão pequena vai para `old/` sozinha, na grande você pergunta | Nada muda sem triagem aprovada pelo usuário | Aplica a regra ao arquivo novo, inclusive criando a pasta de ano ou trimestre. Os arquivos que já estavam lá não se mexem sem triagem |
| Nomes | Só o arquivo novo, que já nasce certo | Por padrão, nenhum. Renomear é proposta separada | Mantém o nome com que o arquivo chegou, salvo pedido do usuário |

A diferença de cautela tem motivo. No modo A você mexe no que acabou de criar, dentro do projeto, e
sabe o que cada arquivo é. No modo B você mexe no que outras pessoas criaram e usam. Um arquivo movido
quebra caminho citado em card de CRM ou em pauta, um nome trocado quebra a referência da equipe, e
o arquivo que parece superado pode ser justamente o que alguém está usando.

## Classificar a mudança

| Tipo | Sinal | Exemplo |
|---|---|---|
| Pequena | Mesma estrutura, mesmo conteúdo, mesma linha de raciocínio: texto corrigido, número ajustado, rótulo trocado, recomendação mais bem embasada | Relatório da v1.3 para a v1.4, com a mesma estrutura, texto corrigido e as recomendações mais bem embasadas |
| Grande | Estrutura nova, recorte novo, reescrita ampla, método trocado, mas substitui a anterior | Relatório que ganhou uma seção nova e teve todos os casos reavaliados com critério novo |
| Nova finalidade | Outro uso ou outro público, e o material anterior **continua em uso** | Versão resumida para uma reunião ao lado da completa; versão para um revisor externo ao lado da do usuário |

Se o pedido muda a finalidade mas não diz se o material anterior continua em uso, pergunte:
"substitui a X ou convive com ela?". Errar para um lado aposenta um arquivo em uso, e errar para o
outro deixa dois vigentes.

Quando for nova finalidade, a finalidade entra no nome-base, antes da versão. Por exemplo,
`analise_revisao_externa_v1.1.xlsx`, e não `analise_v08_revisor.xlsx`. Sufixo
depois da versão é exatamente o que a regra proíbe, e quebra a leitura automática do nome.

## Modo A: versionar

1. Classifique a mudança pela tabela acima.
2. Calcule o nome com `proxima`. Arquivo no padrão antigo (`v04`) ou sem versão gera `v1.1`, e o
   script avisa. Isso é esperado, porque o usuário decidiu não renomear o legado.
3. Salve a versão nova na mesma pasta do arquivo vigente.
4. Trate a anterior conforme o `CLAUDE.md`. O que ele não diz:
   - **Subpasta de antigos com outro nome** (`Old`, `Antigos`): use essa e não crie uma segunda.
   - **Arquivo aberto:** se existir `~$` com o nome dele ou o sistema negar acesso, não force.
     Avise que a versão anterior ficou fora de `old/` porque estava aberta.
   - **Vários formatos:** todos os formatos da versão anterior vão juntos para `old/`.
5. Na entrega, a linha do `CLAUDE.md` mais o que foi para `old/`. Por exemplo: "v1.4 substitui a v1.3,
   mudança pequena, com as recomendações mais bem embasadas. A v1.3 foi para old/."
6. Se a pasta ficou bagunçada, com 3 ou mais materiais vivos na raiz ou mais de 6 arquivos fora de
   `old/`, sugira em uma frase reorganizar pelo modo B. Não reorganize por conta própria, porque o
   `AGENTS.md` dos projetos proíbe mexer na estrutura sem autorização.

**Onde o modo A não atua.** Drive compartilhado, pastas fora do projeto e arquivos cuja exceção de
nome está declarada no `CLAUDE.md` global ou no `AGENTS.md` do projeto. Nesses lugares o nome
existente prevalece. A cópia de um output que
vai para o drive recebe o nome que o drive usa, como a pauta final sem número de versão.

## Modo B: reorganizar

### 1. Delimite o escopo

Confirme a pasta exata e se as subpastas entram. Não amplie o escopo por conta própria. "Organiza a
pasta A" não autoriza mexer na B.

### 2. Inventário, só de leitura

Rode `inventario --recursivo`. No drive, use `--sem-hash` quando houver muitos arquivos, porque ler o
conteúdo força o Google Drive a baixar cada arquivo. O script lista, por material:

- a versão vigente e as candidatas a `old/`;
- os legados;
- e as dúvidas, entre elas:
  - cópia de download `(1)`;
  - `final` ou `revisado` no nome;
  - sufixo depois da versão;
  - dois arquivos disputando o lugar de vigente;
  - o mesmo material com anos diferentes no nome;
  - candidato a old modificado nos últimos 7 dias;
  - arquivo aberto.

O inventário agrupa pelo nome. Ele não sabe o que o arquivo é. Olhe as datas e, quando o nome não
bastar e o arquivo for pequeno, o conteúdo.

### 3. Triagem com o usuário

Apresente uma tabela por pasta:

| # | Arquivo | Material | Proposta | Certeza | Por quê |
|---|---|---|---|---|---|
| 1 | `pauta_v03.docx` | pauta | old/ | certo | superada pela v04, mesmo material |
| 2 | `pauta final.docx` | pauta | perguntar | dúvida | sem versão, pode ser a cópia entregue |

A **proposta** é uma de cinco: fica, `old/`, pasta do material, `99.Arquivo` ou perguntar.

A **certeza** é "certo" só quando nome, data e material não deixam margem. Tudo o que o inventário
marcou como dúvida, e tudo o que você não consegue afirmar, vira "dúvida", e a proposta passa a ser
perguntar. Não decida a dúvida por dedução. O usuário sabe qual arquivo usa, e você não.

Pergunte só o que muda a ação. Um arquivo que fica no lugar de qualquer jeito não precisa virar
pergunta, mesmo que o inventário tenha anotado algo sobre ele: registre como observação na linha e
siga. Lista longa de perguntas sem consequência esconde as poucas que importam.

Em pasta grande, com mais de uns 40 arquivos, ofereça montar um HTML de triagem.
Ele tem uma linha por arquivo, a escolha entre fica, old,
pasta e renomear, e um botão que salva a decisão em JSON. Depois você executa a partir do JSON
salvo. Em pasta pequena, a tabela no chat basta.

### 4. Nomes, numa lista separada

Renomear é outra decisão, com outra lista: "renomear X para Y". No drive, o padrão é **não propor
renomeação em massa**, porque os nomes são compartilhados com a equipe. Proponha só onde o nome atual
atrapalha, como `final`, `(1)` ou dois arquivos com o mesmo nome. O legado `vNN` só é renomeado se o
usuário aprovar a lista.

### 5. Caminhos citados em outros lugares

Antes de mover uma **pasta**, e não só um arquivo solto, procure onde o caminho dela aparece:

- em sistemas externos que guardam caminho (CRM, cards). A lista dos lugares conhecidos de um
  cliente fica na base dele, em `~/Projetos/Base <Cliente>/05.Base_de_Trabalho/Pastas/caminhos-citados.md`.
  Leia esse arquivo antes de mover pasta de cliente que tem base. Se a base existe e o arquivo não,
  diga que falta a lista dos lugares externos e pergunte ao usuário onde o caminho pode estar citado
  antes de mover; não conclua que não há citação só porque a lista não existe;
- nas pautas e nos READMEs do projeto;
- no `CLAUDE.md` e nas skills, quando for pasta do próprio Claude.

Se o caminho for citado, liste onde e pergunte. Mover a pasta deixa o card apontando para um lugar
que não existe, e ninguém percebe até precisar do arquivo.

### 6. Execução, só do que foi aprovado

- Execute em lotes, uma subpasta por vez. O que não foi aprovado fica onde está.
- Antes de mover, grave um manifesto de cada arquivo que vai mudar de lugar. Use hash em pasta local
  e tamanho mais data de modificação no drive, onde o hash forçaria o download.
- Mova sem sobrescrever (`mv -n`). Se o destino já tiver arquivo com o mesmo nome, pare e pergunte.
  Exceção: se forem duas versões do mesmo material com o mesmo número, a mais recente recebe o
  próximo número livre (ex.: a v2.3 mais nova vira v2.4), e não precisa perguntar.
- Nunca apague nada. Arquivo sobrando é problema menor que arquivo perdido.
- Grave o registro das movimentações, com origem e destino por linha, no `06.Outputs` do projeto
  atual, **nunca dentro da pasta reorganizada nem no drive**. É com esse registro que se desfaz a
  operação: basta mover de volta, linha a linha.
- Quando a pasta reorganizada for o próprio `06.Outputs`, grave o registro no `99.Arquivo` do
  projeto, que é o lugar de registro histórico. Se o projeto não tiver `99.Arquivo`, pergunte onde
  gravar.

### 7. Conferência e relatório

Confira que cada destino existe, cada origem saiu, a contagem bate e o manifesto confere. Depois,
relate o que foi movido, o que ficou no lugar, o que foi renomeado, onde está o registro e as dúvidas
que continuam em aberto.

## Modo C: arquivar o que chega

Regra do usuário para pasta que recebe arquivo de fora de forma recorrente:
resultados de empresas acompanhadas, atas e editais, material de conselho, relatórios mensais. O motivo é
achar o arquivo depois pelo período a que ele se refere, sem a pasta virar uma lista corrida.

**Dentro de projeto com a estrutura numerada**, o recebido vai para a `04.Materiais_e_Fontes`, e em
projeto recorrente o período é a subpasta do ciclo, com o nome que a skill `estrutura-de-projeto`
define. A data-base escolhe o ciclo do mesmo jeito (itens 3 e 4 abaixo). Os itens 1, 2 e 5 valem para
pasta de recebidos fora dessa estrutura, como as do drive e as de uma área.

1. **No mínimo, uma pasta por ano:** `2026\`.
2. **Quando a pasta começa a encher, ano e trimestre:** `2026\3T26\`. O sinal é chegar um arquivo
   por mês ou mais. Edital e ata de assembleia, que chegam poucas vezes por ano, ficam só no ano.
   Resultado mensal, que chega todo mês, fica no ano e no trimestre.
3. **O período é o da data-base da informação, não o da data em que o arquivo foi feito ou
   recebido.** A planilha gerencial com os resultados de setembro, elaborada em outubro, vai para
   `3T26`, não para `4T26`. Ache a data-base no nome do arquivo, no texto do e-mail ou no conteúdo
   ("resultados de agosto", "período findo em 30/06", `2026.05` no nome). Para edital e convocação,
   a data-base é a da assembleia.
4. **Sem data-base identificável, use a data do arquivo**: a que estiver no nome ou no documento e,
   na falta delas, a data do e-mail que o trouxe. Diga qual data usou.
5. **Siga a estrutura que a pasta já tem.** Se ela já usa ano e trimestre, ou subpasta de mês para
   envio parcial, como `1T26\Fev` num envio mensal partido, grave no mesmo padrão. Na pasta que
   ainda não tem trimestre, use a grafia que as pastas vizinhas do mesmo drive usam; sem referência,
   `1T26` a `4T26`.

O que pode sem perguntar e o que não pode:

- **Pode:** criar a pasta de ano ou de trimestre que o arquivo novo pede e gravá-lo lá. A regra é do
  usuário, e o arquivo é o que você acabou de receber.
- **Não pode:** mover para dentro dessas pastas os arquivos que já estavam soltos na pasta. Isso é
  reorganização, e segue o modo B. Se a pasta tiver arquivos soltos de outros períodos, sugira a
  reorganização em uma frase na entrega.
- **Passar de ano para ano e trimestre** numa pasta que já tem arquivos no ano também é modo B: os
  arquivos do ano teriam de ser redistribuídos. O arquivo novo entra no padrão que a pasta tem hoje,
  e a sugestão de passar para trimestre vai na entrega.

Na entrega, diga a pasta final e o período, por exemplo: "gravado em `2026\3T26`, data-base setembro
de 2026, pelo título da planilha".

## Subpasta por material

Só quando a pasta estiver bagunçada. Uma pasta por material, com o nome do material, como
`Relatório mensal` ou `Proposta cliente X`, e cada uma com o próprio `old/`. Criar essas subpastas é
reorganização, então proponha antes, com a estrutura de antes e de depois, e espere o ok.

Duplicata pedida pelo usuário não é erro. A mesma versão numa pasta de trabalho e numa pasta de
reunião é intencional. O inventário mostra os arquivos idênticos. Pergunte antes de tratar um
deles como sobra.
