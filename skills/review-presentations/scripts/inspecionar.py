#!/usr/bin/env python3
"""Inventario e diagnostico de um .pptx para revisao de consistencia.

Uso:
    python inspecionar.py deck.pptx
    python inspecionar.py deck.pptx --texto           # inclui o texto integral
    python inspecionar.py deck.pptx --slides 5,7-9    # limita a slides

Le o XML direto, sem depender de python-pptx, para enxergar atributos que a
API esconde (baseline, buFont, herança de tema). Nao modifica o arquivo.

Antes de registrar qualquer achado, leia references/armadilhas.md: varias
coisas que este script mostra parecem erro e nao sao.
"""
import argparse, collections, re, sys, zipfile
import xml.etree.ElementTree as ET
from ordem_slides import slide_order, relationships, hyperlink_resolves

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EMU = 12700.0  # EMU por ponto

# Ponto de partida, nao lista fechada. Reconcilie com a aba "Padroes" da
# revisao anterior antes de confiar: e ela que define o canonico do projeto.
# Termos muito curtos ou ja naturalizados foram deixados de fora de proposito,
# porque geram mais falso positivo do que achado.
TERMOS_ITALICO = [
    "breakeven", "foodservice", "startup", "valuation", "premium", "payroll",
    "flip", "lock-up", "fully diluted", "founders", "ticket", "container",
    "runway", "churn", "pro rata", "due diligence", "earn-out", "carve-out",
]
# Siglas e naturalizados que ficam em redondo mesmo sendo estrangeiros.
REDONDO = {"ebitda", "capex", "opex", "ltm", "sku", "bu", "m&a", "rol", "psf",
           "pmf", "sop", "cagr", "tranche", "tranches", "llc", "board"}


# Espaco comum mais os que o PowerPoint insere ao colar de Word e de navegador:
# inquebravel, de figura e estreito. Todos contam como \s, mas nenhum e achado
# por busca do caractere " " literal.
NBSP = "\u00a0\u2007\u202f"  # inquebravel, de figura, estreito
RE_ESPACOS = re.compile(f"[ {NBSP}]{{2,}}")


def pontos(v):
    return round(int(v) / EMU, 1)


def visivel(s):
    """Espaco nao se enxerga em terminal. Marca cada um, e distingue o nbsp."""
    saida = []
    for c in s:
        saida.append("·" if c == " " else "⍽" if c in NBSP else c)
    return "".join(saida)


def eh_prosa(t):
    """Texto corrido, e nao rotulo. Rotulo curto sem pontuacao costuma ser
    par de rotulo e valor, onde o espaco pode ser alinhamento proposital."""
    return len(t.split()) >= 6 and re.search(r"[.,;:!?]", t) is not None


def classificar_espacos(slide, ocorrencias):
    """Separa typo provavel de possivel formatacao proposital.

    ocorrencias: [(tipo, nome, indice_do_paragrafo, texto, match)]
    Devolve (typos, suspeitos), suspeitos carregando o motivo da duvida.

    O default e suspeito. Se os sinais nao fecharem para typo claro, vai para
    duvida: perguntar custa uma mensagem, desmontar layout proposital custa
    refazer trabalho aprovado.
    """
    por_forma = collections.defaultdict(list)
    for o in ocorrencias:
        por_forma[(o[0], o[1])].append(o)

    typos, suspeitos = [], []
    for (tipo, nome), itens in por_forma.items():
        for _, _, ip, par, m in itens:
            n = len(m.group(0))
            nbsp = any(c in NBSP for c in m.group(0))
            # Pseudo-coluna alinha o FIM da sequencia, que e onde o valor
            # comeca, e nao o inicio, que varia com o tamanho do rotulo.
            # 'Receita' + 6 espacos e 'Custo' + 8 comecam em colunas diferentes
            # e terminam na mesma.
            col = m.end()
            alinhados = [x for x in itens
                         if x[2] != ip and abs(x[4].end() - col) <= 2]
            no_par = sum(1 for x in itens if x[2] == ip)

            if tipo == "forma" and alinhados:
                motivo = (f"{len(alinhados) + 1} sequências terminando na coluna "
                          f"~{col}, em linhas diferentes: parece pseudo-coluna")
            elif n >= 6:
                motivo = f"{n} espaços seguidos: padrão de quebra de linha manual"
            elif n >= 4:
                # Abaixo disso, em prosa, e sujeira de digitacao: 3 espacos no
                # meio de um paragrafo longo nao alinham com nada. Espacamento
                # proposital precisa ser visivel, o que exige bloco grande ou
                # repeticao entre linhas, e as duas situacoes ja saem acima.
                motivo = f"{n} espaços seguidos, demais para sujeira de digitação"
            elif tipo == "forma" and not eh_prosa(par):
                motivo = "parágrafo curto ou sem pontuação: parece rótulo e valor"
            elif no_par > 1:
                motivo = f"{no_par} sequências no mesmo parágrafo"
            else:
                typos.append((slide, tipo, nome, par, m, nbsp))
                continue
            suspeitos.append((slide, tipo, nome, par, m, nbsp, motivo))
    return typos, suspeitos


class Deck:
    def __init__(self, caminho):
        self.z = zipfile.ZipFile(caminho)
        # Ordem exibida (sldIdLst), e não o número do arquivo: depois de
        # reordenar no PowerPoint, slide7.xml pode estar na posição 3.
        self.slides = slide_order(self.z)

    def raiz(self, n):
        return ET.fromstring(self.z.read(self.slides[n - 1]))

    def rels(self, n):
        return {k: r.get("Target") for k, r in relationships(self.z, self.slides[n - 1]).items()}

    def texto(self, n):
        return "".join(t.text or "" for t in self.raiz(n).iter(A + "t"))

    def paragrafos_ctx(self, n):
        """[(tipo, nome_da_forma, texto)], com tipo em {'forma', 'tabela'}.

        O tipo importa para classificar espaco multiplo: dentro de tabela
        ninguem simula coluna com espaco, porque a coluna ja existe.
        """
        raiz = self.raiz(n)
        saida = []
        for sp in raiz.iter(P + "sp"):
            cnv = sp.find(f".//{P}cNvPr")
            nome = cnv.get("name") if cnv is not None else "?"
            for par in sp.iter(A + "p"):
                t = "".join(x.text or "" for x in par.iter(A + "t")).strip()
                if t:
                    saida.append(("forma", nome, t))
        for gf in raiz.iter(P + "graphicFrame"):
            cnv = gf.find(f".//{P}cNvPr")
            nome = cnv.get("name") if cnv is not None else "?"
            for tc in gf.iter(A + "tc"):
                for par in tc.iter(A + "p"):
                    t = "".join(x.text or "" for x in par.iter(A + "t")).strip()
                    if t:
                        saida.append(("tabela", nome, t))
        return saida

    def paragrafos(self, n):
        return [t for _, _, t in self.paragrafos_ctx(n)]

    def formas(self, n):
        """(id, nome, esquerda, topo, largura, altura, corpo_pt, autofit, texto)"""
        saida = []
        for sp in self.raiz(n).iter(P + "sp"):
            cnv = sp.find(f".//{P}cNvPr")
            xfrm = sp.find(f".//{P}spPr/{A}xfrm")
            off = xfrm.find(A + "off") if xfrm is not None else None
            ext = xfrm.find(A + "ext") if xfrm is not None else None
            corpo = sp.find(f".//{A}bodyPr")
            if corpo is not None and corpo.find(A + "normAutofit") is not None:
                fit = "normAutofit"
            elif corpo is not None and corpo.find(A + "spAutoFit") is not None:
                fit = "spAutoFit"
            else:
                fit = "nenhum"
            tam = None
            for rpr in sp.iter(A + "rPr"):
                if rpr.get("sz"):
                    tam = int(rpr.get("sz")) / 100
                    break
            saida.append((
                cnv.get("id") if cnv is not None else "?",
                cnv.get("name") if cnv is not None else "?",
                pontos(off.get("x")) if off is not None else None,
                pontos(off.get("y")) if off is not None else None,
                pontos(ext.get("cx")) if ext is not None else None,
                pontos(ext.get("cy")) if ext is not None else None,
                tam, fit,
                "".join(x.text or "" for x in sp.iter(A + "t")).strip(),
            ))
        return saida

    def runs(self, n):
        """(texto, fonte, tamanho, negrito, italico, baseline, cor, link_rid)"""
        saida = []
        for r in self.raiz(n).iter(A + "r"):
            t = "".join(x.text or "" for x in r.iter(A + "t"))
            pr = r.find(A + "rPr")
            g = (lambda k: pr.get(k)) if pr is not None else (lambda k: None)
            lat = pr.find(A + "latin") if pr is not None else None
            cor = None
            if pr is not None:
                sf = pr.find(A + "solidFill")
                if sf is not None:
                    c = sf.find(A + "srgbClr")
                    cor = c.get("val") if c is not None else "tema"
            hl = pr.find(A + "hlinkClick") if pr is not None else None
            saida.append((
                t, lat.get("typeface") if lat is not None else None,
                g("sz"), g("b"), g("i"), g("baseline"), cor,
                (hl.get(R + "id"), hl.get("action")) if hl is not None else None,
            ))
        return saida


def sec(titulo):
    print(f"\n{'=' * 78}\n### {titulo}\n{'=' * 78}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--texto", action="store_true", help="inclui o texto integral")
    ap.add_argument("--slides", help="ex: 5,7-9")
    args = ap.parse_args()

    d = Deck(args.deck)
    todos = list(range(1, len(d.slides) + 1))
    if args.slides:
        alvo = set()
        for parte in args.slides.split(","):
            if "-" in parte:
                a, b = parte.split("-")
                alvo.update(range(int(a), int(b) + 1))
            else:
                alvo.add(int(parte))
        todos = [s for s in todos if s in alvo]

    texto_total = "".join(d.texto(s) for s in todos)

    sec(f"RESUMO: {len(d.slides)} slides no arquivo, {len(todos)} inspecionados")

    # ---------- F: fontes ----------
    sec("F | FONTES")
    faces = collections.Counter()
    for s in todos:
        for r in d.runs(s):
            faces[r[1] or "(herda do tema)"] += 1
    for k, v in faces.most_common():
        print(f"  {v:5d}  {k}")
    # A dominante sai so entre as fontes explicitas. Incluir "(herda do tema)"
    # inverteria a logica num deck onde a maioria dos runs herda, e marcaria
    # como desvio justamente a fonte correta.
    explicitas = {k: v for k, v in faces.items() if k != "(herda do tema)"}
    if len(explicitas) > 1:
        dominante = max(explicitas, key=explicitas.get)
        print(f"\n  Mais de um typeface explicito. Dominante: {dominante}. Desvios:")
        for s in todos:
            for r in d.runs(s):
                if r[1] and r[1] != dominante:
                    print(f"    slide {s:2d} | {r[1]:12s} | {r[0][:46]!r}")
    print("\n  Lembrete: buFont e fallback de tema nao contam. Ver armadilhas.md")

    # ---------- A: posicoes ----------
    sec("A | POSICOES (pt) E MODO DE AJUSTE")
    for s in todos:
        print(f"-- slide {s} --")
        for f in d.formas(s):
            if f[2] is None:
                continue
            print(f"   L={f[2]:7.1f} T={f[3]:7.1f} {str(f[4]):>7}x{str(f[5]):<7}"
                  f" sz={str(f[6]):>6} fit={f[7]:11s} | {f[1][:24]:26s} | {f[8][:40]!r}")

    # ---------- L: links ----------
    sec("L | HYPERLINKS")
    mapa = {"I": None, "II": None, "III": None, "IV": None}
    for s in todos:
        rels = d.rels(s)
        for r in d.runs(s):
            if not r[7]:
                continue
            rid, acao = r[7]
            destino = rels.get(rid, "")
            estado = "OK" if hyperlink_resolves(d.z, d.slides[s - 1], rid, acao or "") else "MORTO"
            print(f"  [{estado:5s}] slide {s:2d} | {r[0][:44]!r} -> {destino or acao}")
    print("\n  Confira se o rotulo bate com o destino (Anexo I deve ir ao slide do Anexo I).")

    # ---------- I: italico ----------
    sec("I | ITALICO EM TERMO ESTRANGEIRO")
    achou = False
    for s in todos:
        for r in d.runs(s):
            baixo = r[0].lower()
            for termo in TERMOS_ITALICO:
                if re.search(rf"\b{re.escape(termo)}\b", baixo) and r[4] != "1":
                    if termo in REDONDO:
                        continue
                    print(f"  slide {s:2d} | {termo!r} em redondo | {r[0][:52]!r}")
                    achou = True
    if not achou:
        print("  nenhum termo da lista em redondo")
    print(f"\n  Em redondo por regra: {', '.join(sorted(REDONDO))}")

    # ---------- U: numeros ----------
    sec("U | NUMEROS, MOEDA E DATA")
    print("  moeda sem espaco apos o simbolo:",
          re.findall(r"(?:R\$|USD|US\$)\d[^\s]{0,10}", texto_total) or "nenhum")
    print("  numero colado na unidade de magnitude:",
          re.findall(r"(?:R\$|USD)\s?[\d.,]+(?:M|Bi|MM)\b", texto_total) or "nenhum")
    print("  plural indevido abaixo de dois:",
          re.findall(r"[\d.,]*1,\d+ milhões", texto_total) or "nenhum")
    datas = collections.Counter()
    for m in re.findall(r"\b\d{2}/\d{2}/(\d{2,4})\b", texto_total):
        datas[f"ano com {len(m)} digitos"] += 1
    print("  formatos de data:", dict(datas) or "nenhuma data dd/mm")

    # ---------- N: termos ----------
    sec("N | VARIANTES DE GRAFIA DO MESMO TERMO")
    pares = [("pro rata", "pro-rata"), ("foodservice", "food service"),
             ("breakeven", "break-even"), ("cap table", "captable")]
    for a, b in pares:
        ca = len(re.findall(rf"\b{re.escape(a)}\b", texto_total, re.I))
        cb = len(re.findall(rf"\b{re.escape(b)}\b", texto_total, re.I))
        if ca and cb:
            print(f"  CONVIVEM: {a!r} ({ca}x) e {b!r} ({cb}x)")
    anexo_h = re.findall(r"Anexo [IVX]+ - ", texto_total)
    anexo_t = re.findall(r"Anexo [IVX]+ [\u2013\u2014] ", texto_total)
    if anexo_h and anexo_t:
        print(f"  CONVIVEM: anexo com hifen ({len(anexo_h)}x) e com travessao ({len(anexo_t)}x)")

    # ---------- G: higiene textual ----------
    sec("G | ESPACO MULTIPLO")
    typos, suspeitos = [], []
    for s in todos:
        ocorr = []
        for ip, (tipo, nome, par) in enumerate(d.paragrafos_ctx(s)):
            for m in RE_ESPACOS.finditer(par):
                ocorr.append((tipo, nome, ip, par, m))
        t, sus = classificar_espacos(s, ocorr)
        typos += t
        suspeitos += sus

    print("\n-- TYPO PROVAVEL: tratar como erro normal, entra na tabela como 'corrigir' --")
    if not typos:
        print("  nenhum")
    for s, tipo, nome, par, m, nbsp in typos:
        antes = repr(par[m.start() - 1]) if m.start() else "início do parágrafo"
        marca = " COM ESPACO INQUEBRAVEL" if nbsp else ""
        print(f"  slide {s:2d} | {len(m.group(0))} espaços após {antes}{marca}"
              f" | {tipo} {nome[:24]!r}")
        ini, fim = max(0, m.start() - 34), m.end() + 34
        print(f"       {'...' if ini else ''}{visivel(par[ini:fim])}"
              f"{'...' if fim < len(par) else ''}")

    print("\n-- POSSIVEL FORMATACAO PROPOSITAL: PERGUNTE antes de propor correção --")
    print("   Entra na tabela do chat como 'dúvida'. Pode ser pseudo-coluna, quebra")
    print("   de linha manual ou recuo. Corrigir desmonta layout feito de propósito.")
    if not suspeitos:
        print("  nenhum")
    porforma = collections.defaultdict(list)
    for item in suspeitos:
        porforma[(item[0], item[1], item[2])].append(item)
    for (s, tipo, nome), itens in porforma.items():
        print(f"\n  slide {s:2d} | {tipo} {nome[:34]!r}")
        for motivo in dict.fromkeys(i[6] for i in itens):
            print(f"       motivo: {motivo}")
        # Paragrafo inteiro, e nao recorte: e o alinhamento entre as linhas
        # que revela a pseudo-coluna, e recorte esconde isso.
        for par in dict.fromkeys(i[3] for i in itens):
            print(f"       {visivel(par)[:150]}")

    sec("G | HIFEN DE QUEBRA")
    for s in todos:
        for par in d.paragrafos(s):
            for m in re.finditer(r"[a-zà-ú]{2,}-[a-zà-ú]{2,}", par):
                print(f"  slide {s:2d} hifen: {m.group(0)!r} (confirme se e composto legitimo)")

    # ---------- H: higiene do arquivo ----------
    sec("H | HIGIENE")
    for s in todos:
        bruto = d.z.read(d.slides[s - 1]).decode("utf8", "replace")
        if not d.texto(s).strip():
            print(f"  slide {s}: sem texto | formas={bruto.count('<p:sp>')}"
                  f" imagens={bruto.count('<p:pic>')}")

    if args.texto:
        sec("TEXTO INTEGRAL, POR PARAGRAFO")
        for s in todos:
            print(f"\n===== SLIDE {s} =====")
            for par in d.paragrafos(s):
                print("  " + par)


if __name__ == "__main__":
    main()
