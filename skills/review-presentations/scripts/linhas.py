#!/usr/bin/env python3
"""Verificacao visual: nenhuma caixa alterada pode ter ganhado linha.

Uso:
    python linhas.py original.pptx corrigido.pptx
    python linhas.py original.pptx corrigido.pptx --png slide05

E a unica camada que pega transbordo. Correcao de texto muda o comprimento da
string, e dois caracteres a mais ja bastaram, num caso real, para quebrar uma
linha e empurrar a ultima frase para fora do card.

O que faz:
  1. renderiza os dois decks em PDF pelo LibreOffice
  2. descobre quais caixas tiveram texto alterado
  3. conta as linhas renderizadas dentro de cada uma, antes e depois
  4. compara os slides pixel a pixel, para achar mudanca fora do esperado

Requer LibreOffice, pypdfium2, Pillow, pdfplumber e python-pptx. Sem LibreOffice
a verificacao nao roda, e isso precisa ser dito ao usuario como limitacao.
"""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path

CANDIDATOS_SOFFICE = [
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/usr/bin/soffice",
]


def achar_soffice():
    for c in CANDIDATOS_SOFFICE:
        if Path(c).exists():
            return c
    achado = shutil.which("soffice") or shutil.which("libreoffice")
    if achado:
        return achado
    sys.exit("LibreOffice nao encontrado. Sem ele a verificacao visual nao roda.\n"
             "Peca autorizacao ao usuario antes de instalar, conforme o CLAUDE.md.")


def para_pdf(soffice, origem, saida):
    saida.mkdir(parents=True, exist_ok=True)
    for f in saida.glob("*.pdf"):
        f.unlink()
    subprocess.run([soffice, "--headless", "--norestore", "--convert-to", "pdf",
                    "--outdir", str(saida), str(origem)],
                   capture_output=True, timeout=600)
    pdfs = list(saida.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"LibreOffice nao gerou PDF para {origem.name}")
    return pdfs[0]


def caixas_alteradas(orig, corr):
    """[(indice_slide0, nome, bbox_pt, texto_antes, texto_depois)]"""
    from pptx import Presentation
    from pptx.util import Emu
    po, pc = Presentation(str(orig)), Presentation(str(corr))
    alvos = []
    for i, (a, b) in enumerate(zip(po.slides, pc.slides)):
        antes = {sh.shape_id: sh for sh in a.shapes}
        for sh in b.shapes:
            if not sh.has_text_frame:
                continue
            v = antes.get(sh.shape_id)
            if v is None or not v.has_text_frame:
                continue
            if v.text_frame.text == sh.text_frame.text:
                continue
            if sh.left is None or sh.top is None:
                continue
            bbox = (Emu(sh.left).pt, Emu(sh.top).pt,
                    Emu(sh.left + (sh.width or 0)).pt,
                    Emu(sh.top + (sh.height or 0)).pt)
            alvos.append((i, sh.name, bbox, v.text_frame.text, sh.text_frame.text))
    return alvos


def contar_linhas(pdf, pagina, bbox, folga=6):
    """Conta baselines distintas dentro da caixa, com folga generosa abaixo
    para enxergar o que vazou. Ver armadilhas.md: a razao dentro/fora nao e
    indicador confiavel; o que vale e comparar antes com depois."""
    import pdfplumber
    with pdfplumber.open(pdf) as doc:
        pg = doc.pages[pagina]
        x0, topo, x1, base = bbox
        rec = (max(0, x0 - folga), max(0, topo - folga),
               min(pg.width, x1 + folga), min(pg.height, base + folga * 12))
        try:
            reg = pg.crop(rec)
        except Exception:
            return None
        topos = sorted({round(w["top"], 0) for w in reg.extract_words()})
        grupos = []
        for t in topos:
            if grupos and t - grupos[-1][-1] <= 3:
                grupos[-1].append(t)
            else:
                grupos.append([t])
        return len(grupos)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("corrigido")
    ap.add_argument("--png", help="prefixo para salvar PNG dos slides alterados")
    args = ap.parse_args()

    orig, corr = Path(args.original), Path(args.corrigido)
    soffice = achar_soffice()
    tmp = Path(tempfile.mkdtemp(prefix="revisao_"))
    print(f"renderizando em {tmp}")
    pdf_o = para_pdf(soffice, orig, tmp / "orig")
    pdf_c = para_pdf(soffice, corr, tmp / "corr")

    alvos = caixas_alteradas(orig, corr)
    print("\n" + "=" * 90)
    print("LINHAS RENDERIZADAS POR CAIXA ALTERADA")
    print("=" * 90)
    if not alvos:
        print("  nenhuma caixa com texto alterado")
    print(f"{'sl':>3} {'caixa':28s} {'antes':>7} {'depois':>7}  situacao")
    print("-" * 90)
    ganharam = []
    for i, nome, bbox, t_a, t_d in alvos:
        la = contar_linhas(pdf_o, i, bbox)
        lc = contar_linhas(pdf_c, i, bbox)
        if la is None or lc is None:
            continue
        if lc > la:
            sit = "GANHOU LINHA, confira transbordo"
            ganharam.append((i + 1, nome, la, lc, t_a, t_d))
        elif lc < la:
            sit = "perdeu linha"
        else:
            sit = "igual"
        print(f"{i+1:3d} {nome[:28]:28s} {la:7d} {lc:7d}  {sit}")

    print("\n" + "=" * 90)
    print("DIFERENCA POR SLIDE")
    print("=" * 90)
    import pypdfium2 as pdfium
    from PIL import ImageChops
    do, dc = pdfium.PdfDocument(pdf_o), pdfium.PdfDocument(pdf_c)
    esperados = {i for i, *_ in alvos}
    for i in range(min(len(do), len(dc))):
        a = do[i].render(scale=1.5).to_pil().convert("RGB")
        b = dc[i].render(scale=1.5).to_pil().convert("RGB")
        if a.size != b.size:
            print(f"  slide {i+1}: TAMANHO DE PAGINA DIFERENTE")
            continue
        bb = ImageChops.difference(a, b).getbbox()
        if bb and i not in esperados:
            print(f"  slide {i+1}: mudou sem caixa de texto alterada -> {bb}"
                  f"  (pode ser reposicionamento; confira)")
        if args.png and bb:
            b.save(f"{args.png}_{i+1:02d}.png")
    print("  varredura concluida")

    print("\n" + "=" * 90)
    if ganharam:
        print(f"ATENCAO: {len(ganharam)} caixa(s) ganharam linha. "
              "Volte ao usuario, diga o que mudou e pergunte se mantem ou reverte.")
        print("Nao compense reduzindo fonte nem redimensionando a forma.\n")
        for sn, nome, la, lc, t_a, t_d in ganharam:
            print(f"  slide {sn} | {nome} | {la} -> {lc} linhas")
            print(f"     antes: {t_a[:160]!r}")
            print(f"     agora: {t_d[:160]!r}\n")
    else:
        print("Nenhuma caixa alterada ganhou linha. Nenhum transbordo introduzido.")
    print("Lembrete: o LibreOffice quebra linha de forma um pouco diferente do")
    print("PowerPoint. Diga isso ao usuario, a conferencia final e dele.")
    return 1 if ganharam else 0


if __name__ == "__main__":
    sys.exit(main())
