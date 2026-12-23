# -*- coding: utf-8 -*-
"""
Primitivas para montar documento analítico em Word com python-docx.

São primitivas, não um modelo de documento pronto. Elas resolvem o encanamento que
sempre custa tempo e sempre produz os mesmos defeitos (rodapé repetido a cada seção,
página em branco antes de cada título, tabela mais larga que a página). A anatomia
do documento, a ordem das seções e o que vai em cada uma continuam sendo decisão de
quem escreve, a cada trabalho.

Cores, fonte e geometria são parâmetros. Em material de cliente com identidade
própria, passe os valores da skill de marca em vez de aceitar os padrões.

Uso como biblioteca:

    from doc import Documento
    d = Documento(rodape="Nota técnica  |  Uso interno  |  ")
    d.h1("Situação encontrada", num=1)
    d.p("Texto do parágrafo.")
    d.citacao("trecho literal do contrato", fonte="Contrato X, cláusula 4.2",
              autoridade="documento assinado")
    d.explica("Em linguagem simples, isso significa que ...")
    d.tabela(["Empresa", "CNPJ"], [["Alfa", "00.000.000/0001-00"]])
    d.fonte_tabela("Consulta pública, 07/08/2026")
    d.save("saida.docx")

Uso como verificador de um .docx já salvo:

    python doc.py --verificar saida.docx

O verificador mede tabela e imagem contra a largura útil da seção em que estão. É a
checagem que substitui a inspeção página a página quando a exportação para PDF não
estiver disponível, e vale rodar sempre, porque ela é instantânea.
"""

import argparse
import sys

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

ASPA_ABRE = "“"
ASPA_FECHA = "”"
EMU_POR_CM = 360000
TWIPS_POR_CM = 1440 / 2.54


def _hex(valor):
    return RGBColor.from_string(valor.lstrip("#").upper())


# --------------------------------------------------------------- XML cru
# python-docx não expõe sombreamento, borda de parágrafo, cabeçalho repetido nem
# campo de página. Tudo isso é XML na mão.

def _shade(el, cor_hex):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor_hex.lstrip("#").upper())
    el.append(shd)


def sombrear_celula(cell, cor_hex):
    _shade(cell._tc.get_or_add_tcPr(), cor_hex)


def sombrear_paragrafo(par, cor_hex):
    _shade(par._p.get_or_add_pPr(), cor_hex)


def borda_paragrafo(par, lado="left", cor_hex="000000", espessura=18, espaco=8):
    pPr = par._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        pPr.append(pbdr)
    b = OxmlElement("w:" + lado)
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), str(espessura))
    b.set(qn("w:space"), str(espaco))
    b.set(qn("w:color"), cor_hex.lstrip("#").upper())
    pbdr.append(b)


def bordas_tabela(table, cor_hex="D9D9D9", espessura=4):
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(espessura))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), cor_hex.lstrip("#").upper())
        borders.append(e)
    table._tbl.tblPr.append(borders)


def repetir_cabecalho(row):
    """Repete a primeira linha no topo de cada página. Tabela longa sem isso obriga
    o leitor a voltar para descobrir o que é cada coluna."""
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


# --------------------------------------------------------------- documento
class Documento:
    def __init__(
        self,
        fonte="Calibri",
        corpo_pt=10.5,
        cor_texto="000000",
        cor_destaque="1F3864",
        cor_apoio="2E74B5",
        cor_discreta="595959",
        cor_faixa="F2F2F2",
        cor_borda="D9D9D9",
        rodape=None,
        margem_cm=2.2,
        margem_vertical_cm=2.0,
    ):
        self.fonte = fonte
        self.corpo_pt = corpo_pt
        self.cor_texto = _hex(cor_texto)
        self.cor_destaque = _hex(cor_destaque)
        self.cor_apoio = _hex(cor_apoio)
        self.cor_discreta = _hex(cor_discreta)
        self.hex_destaque = cor_destaque.lstrip("#").upper()
        self.hex_faixa = cor_faixa.lstrip("#").upper()
        self.hex_borda = cor_borda.lstrip("#").upper()
        self.rodape = rodape
        self.margem_cm = margem_cm
        self.margem_vertical_cm = margem_vertical_cm

        d = Document()
        st = d.styles["Normal"]
        st.font.name = fonte
        st.font.size = Pt(corpo_pt)
        st.font.color.rgb = self.cor_texto
        # rFonts precisa do eastAsia junto, senão o Word troca a fonte em trecho
        # que ele julga não latino, e o documento sai com duas tipografias.
        st.element.rPr.rFonts.set(qn("w:eastAsia"), fonte)
        pf = st.paragraph_format
        pf.space_after = Pt(6)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.12

        s = d.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(margem_cm)
        s.top_margin = s.bottom_margin = Cm(margem_vertical_cm)
        self.d = d
        self._montar_rodape(s, primeira=True)

    # ---- largura disponível
    def largura_util_cm(self, section=None):
        """Largura de texto da seção, em cm. Tabela e imagem precisam caber nela."""
        s = section or self.d.sections[-1]
        return (s.page_width - s.left_margin - s.right_margin) / Cm(1)

    # ---- runs e blocos
    def _run(self, par, texto, size=None, bold=False, italic=False, cor=None):
        r = par.add_run(texto)
        r.font.name = self.fonte
        r.font.size = Pt(size if size is not None else self.corpo_pt)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = cor if cor is not None else self.cor_texto
        r._element.rPr.rFonts.set(qn("w:eastAsia"), self.fonte)
        return r

    def h1(self, texto, num=None, nova_pagina=False):
        """Título de seção. `nova_pagina` usa page_break_before em vez de inserir uma
        quebra antes: quebra inserida deixa parágrafo vazio, e é assim que aparece
        aquela página em branco que ninguém sabe de onde veio."""
        p = self.d.add_paragraph()
        if nova_pagina:
            p.paragraph_format.page_break_before = True
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        self._run(p, (f"{num}. " if num else "") + texto, size=15, bold=True,
                  cor=self.cor_destaque)
        borda_paragrafo(p, "bottom", self.hex_destaque, espessura=8, espaco=4)
        return p

    def h2(self, texto):
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.keep_with_next = True
        self._run(p, texto, size=12, bold=True, cor=self.cor_destaque)
        return p

    def h3(self, texto):
        p = self.d.add_paragraph()
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        self._run(p, texto, size=self.corpo_pt, bold=True, cor=self.cor_apoio)
        return p

    def p(self, texto=None, partes=None, size=None, align=None, space_after=6):
        """`partes` aceita mistura de str e ("texto", {"bold": True}) para grifar
        dentro do parágrafo sem quebrar em vários."""
        par = self.d.add_paragraph()
        par.paragraph_format.space_after = Pt(space_after)
        par.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
        for item in (partes or [texto]):
            if isinstance(item, str):
                self._run(par, item, size=size)
            else:
                kw = dict(item[1])
                kw.setdefault("size", size)
                self._run(par, item[0], **kw)
        return par

    def bullet(self, texto=None, partes=None, size=None, nivel=0):
        par = self.d.add_paragraph(style="List Bullet")
        par.paragraph_format.left_indent = Cm(0.75 + 0.6 * nivel)
        par.paragraph_format.space_after = Pt(3)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for item in (partes or [texto]):
            if isinstance(item, str):
                self._run(par, item, size=size)
            else:
                kw = dict(item[1])
                kw.setdefault("size", size)
                self._run(par, item[0], **kw)
        return par

    def citacao(self, texto, fonte, autoridade=None):
        """Trecho literal, com a fonte colada embaixo.

        `autoridade` diz o que aquele documento é (assinado, minuta sem assinatura,
        registro público, planilha de trabalho). Preencha sempre que a diferença
        puder mudar a leitura: uma minuta lida como contrato assinado é o tipo de
        erro que atravessa o documento inteiro sem ser notado.
        """
        p1 = self.d.add_paragraph()
        p1.paragraph_format.left_indent = Cm(0.5)
        p1.paragraph_format.space_before = Pt(7)
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.keep_with_next = True
        p1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._run(p1, ASPA_ABRE + texto + ASPA_FECHA, size=self.corpo_pt - 1,
                  italic=True, cor=self.cor_discreta)
        borda_paragrafo(p1, "left", self.hex_destaque)
        sombrear_paragrafo(p1, self.hex_faixa)

        p2 = self.d.add_paragraph()
        p2.paragraph_format.left_indent = Cm(0.5)
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(7)
        rotulo = f"Fonte: {fonte}"
        if autoridade:
            rotulo += f"  [{autoridade}]"
        self._run(p2, rotulo, size=self.corpo_pt - 2, cor=self.cor_discreta)
        borda_paragrafo(p2, "left", self.hex_destaque)
        sombrear_paragrafo(p2, self.hex_faixa)
        return p1, p2

    def explica(self, texto, rotulo="O que isso quer dizer: "):
        """Tradução do trecho citado para linguagem comum. Vem logo depois da
        citação, porque quem lê o documento em geral não abriu o contrato e não tem
        obrigação de decifrar a redação jurídica sozinho."""
        par = self.d.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.5)
        par.paragraph_format.space_after = Pt(10)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._run(par, rotulo, bold=True, cor=self.cor_destaque)
        self._run(par, texto)
        return par

    def nota(self, texto):
        par = self.d.add_paragraph()
        par.paragraph_format.space_after = Pt(9)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._run(par, texto, size=self.corpo_pt - 2, cor=self.cor_discreta)
        return par

    def tabela(self, cabecalho, linhas, larguras=None, size=9, cab_size=9,
               zebra=True):
        """Tabela com cabeçalho colorido e repetido entre páginas.

        `larguras` em cm. Quando omitido, divide a largura útil da seção em partes
        iguais, o que garante que a tabela caiba. Ao informar larguras, confira a
        soma contra `largura_util_cm()`: tabela mais larga que a página é o defeito
        de Word que mais passa despercebido na geração e mais incomoda na leitura.

        Célula que começa com ** sai em negrito, para destacar linha de total.
        """
        n = len(cabecalho)
        if larguras is None:
            larguras = [self.largura_util_cm() / n] * n

        t = self.d.add_table(rows=1, cols=n)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        bordas_tabela(t, self.hex_borda)

        hdr = t.rows[0]
        repetir_cabecalho(hdr)
        for i, texto in enumerate(cabecalho):
            c = hdr.cells[i]
            c.width = Cm(larguras[i])
            sombrear_celula(c, self.hex_destaque)
            par = c.paragraphs[0]
            par.paragraph_format.space_before = Pt(2)
            par.paragraph_format.space_after = Pt(2)
            self._run(par, texto, size=cab_size, bold=True,
                      cor=RGBColor(0xFF, 0xFF, 0xFF))

        for j, linha in enumerate(linhas):
            row = t.add_row()
            for i, texto in enumerate(linha):
                c = row.cells[i]
                c.width = Cm(larguras[i])
                if zebra and j % 2 == 1:
                    sombrear_celula(c, self.hex_faixa)
                par = c.paragraphs[0]
                par.paragraph_format.space_before = Pt(2)
                par.paragraph_format.space_after = Pt(2)
                texto = str(texto)
                self._run(par, texto.replace("**", ""), size=size,
                          bold=texto.startswith("**"))

        self.d.add_paragraph().paragraph_format.space_after = Pt(4)
        return t

    def fonte_tabela(self, texto):
        """Linha de fonte da tabela imediatamente anterior."""
        par = self.d.paragraphs[-1]
        par.paragraph_format.space_after = Pt(10)
        self._run(par, "Fonte: " + texto, size=self.corpo_pt - 2.5,
                  cor=self.cor_discreta)
        return par

    def imagem(self, caminho, largura_cm=None):
        """Imagem centralizada. Sem largura informada, ocupa a largura útil da seção
        corrente, que é o que se quer num diagrama em página paisagem."""
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(4)
        par.add_run().add_picture(caminho, width=Cm(largura_cm or self.largura_util_cm()))
        return par

    # ---- seções
    def _montar_rodape(self, section, primeira=False):
        """Só a primeira seção monta rodapé próprio. As seguintes herdam.

        Sem is_linked_to_previous, cada nova seção ganha um rodapé vazio e o Word
        acaba mostrando o texto repetido ou perdendo a numeração.
        """
        if not primeira:
            section.footer.is_linked_to_previous = True
            return
        if not self.rodape:
            return
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        self._run(p, self.rodape, size=8, cor=self.cor_discreta)
        self._campo_pagina(p)

    def _campo_pagina(self, par):
        """Campo PAGE. Número escrito como texto para de valer assim que o documento
        cresce uma página."""
        r = par.add_run()
        r.font.name = self.fonte
        r.font.size = Pt(8)
        r.font.color.rgb = self.cor_discreta
        ini = OxmlElement("w:fldChar")
        ini.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = " PAGE "
        fim = OxmlElement("w:fldChar")
        fim.set(qn("w:fldCharType"), "end")
        r._r.append(ini)
        r._r.append(instr)
        r._r.append(fim)

    def secao_paisagem(self, margem_cm=1.5):
        """Página deitada para diagrama largo. Lembre de voltar com secao_retrato()."""
        s = self.d.add_section(WD_SECTION.NEW_PAGE)
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = Cm(29.7), Cm(21.0)
        s.left_margin = s.right_margin = Cm(margem_cm)
        s.top_margin = s.bottom_margin = Cm(margem_cm)
        self._montar_rodape(s)
        return s

    def secao_retrato(self):
        s = self.d.add_section(WD_SECTION.NEW_PAGE)
        s.orientation = WD_ORIENT.PORTRAIT
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(self.margem_cm)
        s.top_margin = s.bottom_margin = Cm(self.margem_vertical_cm)
        self._montar_rodape(s)
        return s

    def save(self, path):
        self.d.save(path)
        return path


# --------------------------------------------------------------- verificação
def _indice_por_secao(doc):
    """Mapeia cada tabela e cada parágrafo do corpo à seção em que está.

    O Word marca o fim de uma seção com um sectPr dentro do último parágrafo dela.
    Percorrer o corpo na ordem e contar esses marcadores é o que permite comparar
    cada objeto com a largura da página certa, e não com a da primeira.
    """
    idx = 0
    mapa = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.split("}")[-1]
        if tag in ("p", "tbl"):
            mapa.append((tag, child, idx))
            if tag == "p":
                pPr = child.find(qn("w:pPr"))
                if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
                    idx += 1
    return mapa


def verificar(caminho):
    """Mede tabela e imagem contra a largura útil da seção em que estão.

    Não substitui olhar o documento, mas pega o defeito que a leitura do texto
    extraído nunca mostra: o objeto que estoura a página.
    """
    doc = Document(caminho)
    larguras = []
    for s in doc.sections:
        util = (s.page_width - s.left_margin - s.right_margin) / Cm(1)
        orient = "paisagem" if s.page_width > s.page_height else "retrato"
        larguras.append(util)
        print(f"seção {len(larguras) - 1}: {orient}, largura útil {util:.2f} cm")

    problemas = 0
    n_tab = n_img = 0
    for tag, el, sec in _indice_por_secao(doc):
        util = larguras[min(sec, len(larguras) - 1)]
        if tag == "tbl":
            n_tab += 1
            grid = el.find(qn("w:tblGrid"))
            if grid is None:
                continue
            total = sum(
                int(c.get(qn("w:w")) or 0) for c in grid.findall(qn("w:gridCol"))
            ) / TWIPS_POR_CM
            if total > util + 0.05:
                problemas += 1
                print(f"  TABELA {n_tab} (seção {sec}): {total:.2f} cm em {util:.2f} cm úteis")
        else:
            for ext in el.iter(qn("wp:extent")):
                n_img += 1
                cm = int(ext.get("cx") or 0) / EMU_POR_CM
                if cm > util + 0.05:
                    problemas += 1
                    print(f"  IMAGEM {n_img} (seção {sec}): {cm:.2f} cm em {util:.2f} cm úteis")

    print(f"\n{n_tab} tabelas, {n_img} imagens, {len(larguras)} seções")
    print(f"objetos fora da largura útil: {problemas}")
    return problemas


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Verificador de largura de um .docx")
    ap.add_argument("--verificar", metavar="ARQUIVO", required=True)
    args = ap.parse_args()
    sys.exit(1 if verificar(args.verificar) else 0)
