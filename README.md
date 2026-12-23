# Claude-geral-pt

Skills, um subagente e um `CLAUDE.md` global reutilizáveis para o [Claude Code](https://claude.com/claude-code), em português, para trabalho profissional: planilhas e modelos financeiros em Excel, apresentações, documentos analíticos em Word, revisão de qualidade de decks prontos e a organização em volta disso (estrutura de projeto, status de projeto, versões e retrospectiva de sessão).

O fio condutor são entregáveis que citam as fontes, declaram as lacunas e se sustentam sozinhos.

Esta é a versão original, em português, do repositório [Claude-geral](https://github.com/DFerro237/Claude-geral), que traz o mesmo conteúdo traduzido para o inglês.

## O que tem aqui

| Item | Tipo | Para que serve |
|---|---|---|
| [`CLAUDE.md`](CLAUDE.md) | instruções globais | Um `~/.claude/CLAUDE.md` padrão: precedência, estilo de resposta, perguntas, arquivos e git, escrita, evidência, uso de skills, versionamento de entregáveis, saneamento de arquivos entregues, modelo e esforço por tarefa e retrospectiva de sessão. |
| [`projetos-raiz/AGENTS.md`](projetos-raiz/AGENTS.md) | instruções da pasta de projetos | O `~/Projetos/AGENTS.md`, lido por qualquer IA (Claude, Codex, Gemini): um git por projeto, o `AGENTS.md` de cada projeto como fonte das regras comuns, várias IAs no mesmo projeto (divisão por arquivo, subpasta de trabalho por IA, nada de reverter trabalho alheio) e o `STATUS.md` como primeira leitura e handoff. |
| [`professional-spreadsheets`](skills/professional-spreadsheets/) | skill | Planilhas e modelos financeiros em Excel (valuation, DCF, projeções, fluxo de caixa, orçamento, cap table) que preservam estrutura, fórmulas, rastreabilidade e checks. |
| [`create-professional-presentations`](skills/create-professional-presentations/) | skill | Decks no estilo consultoria: títulos-ação, texto estruturado, exibits com fonte, mais um verificador geométrico de sobreposição e margens. |
| [`create-executive-summary`](skills/create-executive-summary/) | skill | Slide de sumário executivo que condensa contexto, conclusões, recomendação e decisão de forma autossuficiente. |
| [`review-presentations`](skills/review-presentations/) | skill | Pente fino em deck pronto (digitação, termos, fontes, itálico, posições, links), com cada achado confirmado antes de qualquer alteração e registro de erros em Excel. |
| [`analytical-documents`](skills/analytical-documents/) | skill | Memorandos, pareceres, notas técnicas e relatórios de diligência em Word, com citação de fonte, lacunas declaradas e verificador do `.docx`. |
| [`estrutura-de-projeto`](skills/estrutura-de-projeto/) | skill | Estrutura de pastas numeradas para projeto complexo (contexto, rotinas, templates oficiais, referências de estilo, fontes, trabalho, saídas, arquivo): cria projeto novo ou importa a estrutura num projeto que cresceu, organiza ciclos recorrentes, diz onde ficam templates e bases compartilhadas e arquiva projeto encerrado. Monta as pastas e os READMEs a partir do próprio texto, sem pasta-modelo. |
| [`status-projeto`](skills/status-projeto/) | skill | Constrói e atualiza o `STATUS.md` na raiz do projeto, para que outra sessão ou outra IA retome o trabalho sem reler tudo. |
| [`versoes-e-pastas`](skills/versoes-e-pastas/) | skill | O padrão de versões `vX.Y` (mudança pequena, grande, nova finalidade, anterior para `old/`) e a reorganização cuidadosa de pastas existentes, com script de apoio. |
| [`retroalimentacao`](skills/retroalimentacao/) | skill | Fecha a sessão com o bloco "Challenges": o atrito que custou tempo, onde cada aprendizado deve morar, aplicado só com aprovação e registrado. |
| [`conferente-de-fatos`](agents/conferente-de-fatos.md) | subagente | Confere um entregável pronto contra as fontes: afirmação sem lastro, conclusão mais forte que a prova, números que não batem. Não altera nada, devolve os achados. |

## Instalação

### Skills e subagente, como plugin

No terminal:

```
claude plugin install trabalho-profissional --marketplace DFerro237/Claude-geral-pt
```

Ou, dentro do Claude Code:

```
/plugin marketplace add DFerro237/Claude-geral-pt
/plugin install trabalho-profissional@dferro237
```

O plugin traz as 9 skills e o subagente. Para receber as atualizações, rode `claude plugin update trabalho-profissional@dferro237`, ou ligue a atualização automática em `/plugin` > Marketplaces. As skills do plugin também podem ser chamadas como `/trabalho-profissional:<skill>`.

### Instruções gerais e pasta de projetos, por cópia

Plugin não instala `CLAUDE.md` nem `AGENTS.md`, então estes dois vão à mão:

1. Coloque o `CLAUDE.md` em `~/.claude/CLAUDE.md`. Se você já tem um, incorpore as seções que quiser em vez de substituir, e acrescente suas regras pessoais de estilo onde o arquivo mostra um exemplo.
2. Coloque `projetos-raiz/AGENTS.md` em `~/Projetos/AGENTS.md`, a pasta que guarda os seus projetos. Se usar outra pasta, ajuste o caminho também no `CLAUDE.md`.
3. Para um projeto complexo novo, peça ao Claude que o crie com a skill `estrutura-de-projeto`, que monta as pastas, os READMEs, o `AGENTS.md`, o `CLAUDE.md` e o `STATUS.md`. Projeto simples pode continuar sendo uma pasta comum.

Um atalho: abra o Claude Code e peça "instala o plugin trabalho-profissional de DFerro237/Claude-geral-pt e copia o CLAUDE.md e o projetos-raiz/AGENTS.md conforme o README".

### Sem plugin

Se preferir copiar tudo à mão, copie cada pasta de `skills/` para `~/.claude/skills/` e `agents/conferente-de-fatos.md` para `~/.claude/agents/`. O Claude Code descobre skills e agentes na sessão seguinte. Instale só o que for usar; cada skill cita as outras com que trabalha, e as referências cruzadas pressupõem os nomes usados aqui.

## Requisitos

- As skills de documento são uma camada de convenções sobre as skills nativas `docx`, `xlsx`, `pptx` e `pdf` da Anthropic, que continuam responsáveis pelas ferramentas de arquivo. Mantenha-as ativas.
- Os scripts em Python pedem Python 3 com `python-docx` (`analytical-documents`), `python-pptx` (`create-professional-presentations`) e `python-pptx`, `openpyxl`, `pdfplumber`, `pypdfium2` e `Pillow`, além do LibreOffice (`review-presentations`). `versoes-e-pastas` usa só a biblioteca padrão.
- Onde uma skill menciona o seu `CLAUDE.md`, refere-se às regras do `CLAUDE.md` deste repositório ou às que você definir. As skills funcionam também sem ele.

## Autor e licença

Mantido por DFerro237. Licença MIT (veja [`LICENSE`](LICENSE)).
