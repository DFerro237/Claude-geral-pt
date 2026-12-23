# Texto dos READMEs das pastas

Use ao criar as pastas. Adapte só o que for do projeto (por exemplo, apontar para a base do cliente). Cada README começa com `# Uso de <pasta>`.

## 00.Contexto_Claude

Contexto **deste** projeto: pedido, escopo, combinados com quem pediu, ficha, desenho, plano. Regras do projeto ficam no `AGENTS.md` da raiz; o estado atual, no `STATUS.md`.

- Leia um contexto só quando ele corresponder à tarefa. Não leia a pasta inteira por padrão.
- Snapshot datado (com mês no nome) é validado contra o material vigente antes de virar fato.
- Contexto do cliente que vale para vários projetos não fica aqui: fica na base do cliente. Aponte para ela neste README em vez de copiar.
- Não crie, altere ou exclua contexto sem autorização do usuário.

## 01.Prompts_e_Rotinas

Prompts e rotinas que só este projeto usa e que nenhuma skill cobre. Uma rotina é ponteiro curto: objetivo, skills a carregar, entradas e sequência. Nunca cópia de skill.

- Execute uma rotina daqui quando o usuário a citar. Se houver uma claramente aplicável e não citada, informe e peça direcionamento.
- Pode ficar só com este README.

## 02.Templates_oficiais

Template exclusivo deste projeto. Template de marca de um cliente, usado em vários projetos, fica na base do cliente; template genérico fica em `~/Projetos/_Modelos`.

- **Autoridade:** normativo sobre forma (cor, fonte, logo, layout). O template vence as referências da 03, perde para o material que está sendo editado e para instrução do usuário.
- **Nunca é fonte de fato:** texto de preenchimento, números e nomes de exemplo existem só para mostrar a forma.
- Gere o entregável em cópia, na 06; preserve o original.
- Pode ficar só com este README.

## 03.Referências_de_Padrão

Materiais já feitos que mostram como o trabalho é escrito e estruturado: edições anteriores, versões aprovadas de material recorrente, exemplos externos de forma.

- **Autoridade:** descritiva. Mostra o padrão praticado (estilo, densidade, anatomia, convenções de fonte e rodapé), não obriga layout.
- **Nunca é fonte de fato:** dado, número, data e conclusão de edição antiga não se reutilizam.
- Em trabalho recorrente, esta pasta é uma só para todos os ciclos.
- Selecione só o comparável à entrega; não leia a pasta toda.

## 04.Materiais_e_Fontes

Fontes e evidências da tarefa: relatórios, planilhas, balancetes, documentos recebidos, transcrições, atas, e-mails exportados, fontes externas baixadas.

- É a fonte principal. Avalie data, origem e consistência antes de tratar material antigo ou contraditório como definitivo.
- Consulta feita na hora a base pública também é fonte: registre a data e o que ela prova e não prova; salve aqui o resultado, com a data no nome, quando for material.
- Em trabalho recorrente, uma subpasta por ciclo.
- Não altere os arquivos daqui; copie para a pasta aplicável quando precisar derivar.

## 05.Base_de_Trabalho

Arquivo-base a partir do qual sai a nova versão: a versão vigente de pauta, relatório, apresentação ou planilha; modelo direto da nova versão.

- Não altere diretamente; a versão derivada vai para a 06.
- Confirme que o arquivo-base é compatível com o período e o escopo da tarefa.
- Não é fonte de fato quando há material mais novo na 04.

## 06.Outputs

Entregáveis criados ou atualizados. Versões seguem a skill `versoes-e-pastas`: `nome_vX.Y.ext`, sem sobrescrever o que foi entregue; versão superada vai para o `old/` da mesma pasta.

- Não é fonte de tarefa nova sem confirmar que o entregável continua vigente.
- Em trabalho recorrente, uma subpasta por ciclo.

## 99.Arquivo

O que saiu de circulação por inteiro dentro do projeto: entregável abandonado, contexto substituído, arquivo-base superado. Versão superada de material ainda em uso vai para o `old/` da pasta dele, não para cá.

- Nada aqui é fonte atual. Consulte só para histórico ou comparação.
- Não edite e não use para rascunho.
