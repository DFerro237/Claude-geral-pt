#!/usr/bin/env python3
"""Helpers de edicao de .pptx que preservam formatacao.

Importe em vez de rodar direto:

    import sys; sys.path.insert(0, "<pasta scripts>")
    from editar import abrir, substituir, italizar, mover, redimensionar_fonte, religar

    prs = abrir("original.pptx", "corrigido.pptx")   # copia e abre a copia
    substituir(prs.slides[6], "USD 10M", "USD 10 M")
    italizar(prs.slides[14], "ticket")
    mover(prs.slides[10], "Próximos passos", topo=75.7)
    prs.save("corrigido.pptx")

Existe porque o texto do PowerPoint vive fragmentado em runs: `foodservice`
pode estar partido em `food` + `service`, e `Anexo III` em `Anexo II` + `I`.
Substituicao direta no XML erra nesses casos e destroi formatacao.
Ver references/armadilhas.md.
"""
import copy, shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


# ---------------------------------------------------------------- navegacao
def abrir(origem, destino=None):
    """Copia origem para destino e abre a copia. Sem destino, abre no lugar."""
    if destino:
        shutil.copy2(origem, destino)
        return Presentation(destino)
    return Presentation(origem)


def _formas(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:  # grupo
            yield from _formas(sh.shapes)


def paragrafos(slide):
    """Todos os paragrafos do slide, inclusive dentro de tabelas e grupos."""
    for sh in _formas(slide.shapes):
        if sh.has_text_frame:
            yield from sh.text_frame.paragraphs
        if getattr(sh, "has_table", False) and sh.has_table:
            for linha in sh.table.rows:
                for celula in linha.cells:
                    yield from celula.text_frame.paragraphs


def forma_por_texto(slide, prefixo):
    """Primeira forma cujo texto comeca com o prefixo. Nome de forma repete;
    texto identifica melhor."""
    for sh in _formas(slide.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip().startswith(prefixo):
            return sh
    return None


# ---------------------------------------------------------------- texto
def _trocar_no_paragrafo(par, antigo, novo):
    runs = list(par.runs)
    if not runs:
        return False
    textos = [r.text for r in runs]
    inteiro = "".join(textos)
    i = inteiro.find(antigo)
    if i < 0:
        return False
    fim = i + len(antigo)
    faixas, pos = [], 0
    for t in textos:
        faixas.append((pos, pos + len(t)))
        pos += len(t)
    # O texto novo entra inteiro no primeiro run da faixa; os demais perdem
    # so o pedaco que lhes cabia. Assim a formatacao do inicio prevalece.
    for k, (ini, term) in enumerate(faixas):
        if term <= i or ini >= fim:
            continue
        a = max(i, ini) - ini
        b = min(fim, term) - ini
        runs[k].text = textos[k][:a] + (novo if ini <= i < term else "") + textos[k][b:]
    return True


def substituir(slide, antigo, novo, todas=False):
    """Troca `antigo` por `novo` preservando formatacao. Devolve quantas trocas."""
    n = 0
    for par in paragrafos(slide):
        while _trocar_no_paragrafo(par, antigo, novo):
            n += 1
            if not todas:
                return n
    return n


def substituir_no_deck(prs, antigo, novo):
    """Aplica a troca em todos os slides. Devolve o total."""
    return sum(substituir(sl, antigo, novo, todas=True) for sl in prs.slides)


# ---------------------------------------------------------------- italico
def italizar(slide, palavra, apenas_palavra=True):
    """Poe `palavra` em italico, partindo o run quando ela e so um pedaco.

    apenas_palavra=True garante que so o termo estrangeiro receba italico,
    e nao a palavra portuguesa ao lado (`ticket` sim, `medio` nao).
    """
    for par in paragrafos(slide):
        for r in list(par.runs):
            t = r.text
            if palavra not in t:
                continue
            if r.font.italic and (t.strip() == palavra or not apenas_palavra):
                return True
            i = t.find(palavra)
            pedacos = ((t[:i], False), (palavra, True), (t[i + len(palavra):], False))
            pai = r._r.getparent()
            onde = list(pai).index(r._r)
            novos = []
            for seg, ital in pedacos:
                if seg == "":
                    continue
                nr = copy.deepcopy(r._r)
                nr.find(qn("a:t")).text = seg
                pr = nr.find(qn("a:rPr"))
                if pr is None:
                    pr = nr.makeelement(qn("a:rPr"), {})
                    nr.insert(0, pr)
                if ital:
                    pr.set("i", "1")
                novos.append(nr)
            for e in reversed(novos):
                pai.insert(onde, e)
            pai.remove(r._r)
            return True
    return False


# ---------------------------------------------------------------- posicao
def mover(slide, prefixo_texto, esquerda=None, topo=None):
    """Reposiciona em pontos. Nao mexe em tamanho."""
    sh = forma_por_texto(slide, prefixo_texto)
    if sh is None:
        return False
    if esquerda is not None:
        sh.left = Pt(esquerda)
    if topo is not None:
        sh.top = Pt(topo)
    return True


def redimensionar_fonte(slide, prefixo_texto, pontos):
    sh = forma_por_texto(slide, prefixo_texto)
    if sh is None:
        return False
    for par in sh.text_frame.paragraphs:
        for r in par.runs:
            r.font.size = Pt(pontos)
    return True


# ---------------------------------------------------------------- links
def religar(prs, slide_origem_idx, texto_do_link, slide_destino_idx):
    """Recria hyperlink interno morto. Indices em base 1.

    Link desativado aparece como r:id vazio com action=ppaction://noaction.
    """
    origem = prs.slides[slide_origem_idx - 1]
    destino = prs.slides[slide_destino_idx - 1]
    rid = origem.part.relate_to(destino.part, RT.SLIDE)
    for par in paragrafos(origem):
        for r in par.runs:
            if r.text.strip() != texto_do_link:
                continue
            pr = r._r.find(qn("a:rPr"))
            if pr is None:
                continue
            hl = pr.find(qn("a:hlinkClick"))
            if hl is None:
                hl = pr.makeelement(qn("a:hlinkClick"), {})
                pr.append(hl)
            hl.set(qn("r:id"), rid)
            hl.set("action", "ppaction://hlinksldjump")
            return rid
    return None


def deslinkar(slide, texto_exato):
    """Remove o hyperlink de um run sem apagar o texto."""
    for par in paragrafos(slide):
        for r in par.runs:
            if r.text != texto_exato:
                continue
            pr = r._r.find(qn("a:rPr"))
            if pr is None:
                continue
            hl = pr.find(qn("a:hlinkClick"))
            if hl is not None:
                pr.remove(hl)
                return True
    return False
