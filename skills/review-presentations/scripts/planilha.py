#!/usr/bin/env python3
"""Gera a planilha de revisao, tres abas, no formato que o projeto ja usa.

Uso:
    python planilha.py --config achados.json --saida "AAAA.MM.DD_Erros identificados Claude na V15.xlsx"

Formato do achados.json:

{
  "versao": "V15",
  "cor_cabecalho": "404040",
  "corrigido_em": "V15_Revisão Claude",
  "erros": [
    {"id": "G01", "slide": 11, "categoria": "Gramática e grafia",
     "item": "Typo no rótulo de prazo", "esta": "Prozo estimado",
     "deveria": "Prazo estimado", "prioridade": "Alta",
     "observacao": "Os outros três cards já grafavam certo."}
  ],
  "nao_corrigidos": [
    {"id": "A01", "slide": 5, "categoria": "Alinhamento e grid",
     "item": "Título fora do padrão", "prioridade": "-",
     "motivo": "Decisão do usuário", "detalhe": "Slide congelado."}
  ],
  "padroes": [
    {"dimensao": "Termo", "elemento": "pro rata", "padrao": "itálico, sem hífen",
     "observacao": ""}
  ]
}

`cor_cabecalho` e o hex da cor do cabecalho das abas, sem #. Informe a cor principal da
skill de marca do cliente, quando houver, para a planilha sair na identidade dele; sem ela,
fica o cinza neutro 404040.

`slide` aceita numero ou texto como "5; 8; 10". `corrigido_em` preenche a coluna
Corrigido de todos os erros, e so deve ser informado depois da verificacao ter
passado: a coluna registra o que foi conferido no arquivo, nao a intencao.
"""
import argparse, json, sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

MOTIVOS = {
    "Decisão do usuário",
    "Desconfigura layout/design",
    "Não é erro (reclassificado)",
    "Dúvida",
    "Decisão pendente",
    "Risco alto / benefício baixo",
}

CABECALHO = Font(bold=True, color="FFFFFF")
FUNDO_PADRAO = "404040"   # cinza neutro; a cor do cliente vem de cor_cabecalho


def aba(ws, colunas, linhas, larguras, fundo):
    ws.append(colunas)
    for c in range(1, len(colunas) + 1):
        cel = ws.cell(1, c)
        cel.font = CABECALHO
        cel.fill = PatternFill("solid", fgColor=fundo)
        cel.alignment = Alignment(vertical="center")
    for l in linhas:
        ws.append(list(l))
    for i, w in enumerate(larguras, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for linha in ws.iter_rows(min_row=2):
        for cel in linha:
            cel.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "A2"
    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--saida", required=True)
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf8"))
    versao = cfg.get("versao", "")
    marca = cfg.get("corrigido_em", "")
    corrigido = f"Sim ({marca})" if marca else ""
    fundo = str(cfg.get("cor_cabecalho") or FUNDO_PADRAO).lstrip("#")

    erros = cfg.get("erros", [])
    nao = cfg.get("nao_corrigidos", [])
    padroes = cfg.get("padroes", [])

    # --- validacoes que evitam planilha inconsistente ---
    ids = [e["id"] for e in erros] + [n["id"] for n in nao]
    repetidos = {i for i in ids if ids.count(i) > 1}
    if repetidos:
        sys.exit(f"IDs repetidos entre as abas: {sorted(repetidos)}")
    invalidos = {n.get("motivo") for n in nao} - MOTIVOS
    if invalidos:
        print(f"AVISO: motivos fora da taxonomia: {sorted(invalidos)}", file=sys.stderr)
        print(f"       esperados: {sorted(MOTIVOS)}", file=sys.stderr)

    wb = Workbook()
    ws = wb.active
    ws.title = f"Erros {versao}".strip()
    aba(ws,
        ["ID", "Slide", "Categoria", "Item", "Está", "Deveria ser",
         "Prioridade", "Corrigido", "Observação"],
        [(e["id"], e.get("slide", ""), e.get("categoria", ""), e.get("item", ""),
          e.get("esta", ""), e.get("deveria", ""), e.get("prioridade", ""),
          corrigido, e.get("observacao", "")) for e in erros],
        [8, 12, 22, 38, 42, 42, 11, 24, 52], fundo)

    aba(wb.create_sheet("Não corrigidos"),
        ["ID", "Slide", "Categoria", "Item", "Prioridade", "Motivo", "Detalhe"],
        [(n["id"], n.get("slide", ""), n.get("categoria", ""), n.get("item", ""),
          n.get("prioridade", "-"), n.get("motivo", ""), n.get("detalhe", ""))
         for n in nao],
        [8, 16, 22, 44, 11, 28, 70], fundo)

    aba(wb.create_sheet("Padrões"),
        ["Dimensão", "Elemento", "Padrão", "Observação"],
        [(p.get("dimensao", ""), p.get("elemento", ""), p.get("padrao", ""),
          p.get("observacao", "")) for p in padroes],
        [14, 30, 44, 64], fundo)

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    wb.save(saida)
    print(f"salvo: {saida}")
    print(f"  Erros {versao}: {len(erros)} | Não corrigidos: {len(nao)} | Padrões: {len(padroes)}")
    print(f"  IDs únicos: {len(set(ids))} de {len(ids)}")
    if not padroes:
        print("  AVISO: aba Padrões vazia. Ela é o ativo que sobrevive à revisão,")
        print("         e é o que evita a próxima levantar os mesmos falsos positivos.")


if __name__ == "__main__":
    main()
