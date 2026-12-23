# -*- coding: utf-8 -*-
"""
Checagem geométrica de um .pptx: sobreposição de objetos e elemento fora da margem.

Por que existe: a inspeção visual de slide renderizado é cara e falha. Em decks de
30 ou 40 slides, sobreposição de poucos milímetros passa despercebida na imagem e
aparece na tela do usuário. Esta checagem compara as caixas dos objetos direto no
arquivo, em segundos, com precisão que o olho não tem.

O que ela NÃO faz: não vê texto que transborda dentro da própria caixa, contraste,
hierarquia nem qualidade do slide. A inspeção visual continua necessária depois.

Uso:
    python checar.py deck.pptx
    python checar.py deck.pptx --margem 0.4 --com-imagens
    python checar.py deck.pptx --slides 3,7,12-15

Saída: uma linha por achado, mais um resumo. Código de saída 1 quando há achado,
0 quando está limpo, para encadear em verificação automática.

Depende só de python-pptx.
"""

import argparse
import sys

from pptx import Presentation
from pptx.util import Emu

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:  # Python < 3.7
    pass


# Entram na comparação os objetos que ocupam espaço visível: texto, tabela, grupo e
# caixa preenchida. Ficam de fora fio, conector e grafismo decorativo, que existem
# para passar por baixo do conteúdo. Em organograma o conector cruza caixa o tempo
# todo, e isso é correto.
#
# A caixa preenchida sem texto próprio precisa entrar: no padrão comum de montar um
# card como retângulo colorido com caixas de texto por cima, é ela que define a área
# ocupada. Deixá-la de fora esconde justamente a tabela que encosta no card de baixo,
# que é o defeito mais frequente. Retângulo que cobre quase todo o slide é fundo de
# divisória e continua fora, senão todo slide de capítulo vira achado.
TIPO_TEXTO = "TEXTO"
TIPO_TABELA = "TABELA"
TIPO_GRUPO = "GRUPO"
TIPO_IMAGEM = "IMAGEM"
TIPO_CAIXA = "CAIXA"

_GRUPO = 6      # MSO_SHAPE_TYPE.GROUP
_IMAGEM = 13    # MSO_SHAPE_TYPE.PICTURE
_AUTO = 1       # MSO_SHAPE_TYPE.AUTO_SHAPE
FRACAO_FUNDO = 0.55   # acima disso a forma é tratada como fundo, não como card


def _caixa(shape):
    """Posição e tamanho em polegadas, ou None quando a forma não os expõe."""
    try:
        return (
            Emu(shape.left).inches,
            Emu(shape.top).inches,
            Emu(shape.width).inches,
            Emu(shape.height).inches,
        )
    except (TypeError, AttributeError):
        return None


def _texto_do_grupo(shape, limite=3):
    """Texto dos filhos de um grupo, só para rotular o achado."""
    partes = []
    for filho in shape.shapes:
        if getattr(filho, "shape_type", None) == _GRUPO:
            partes.extend(_texto_do_grupo(filho, limite))
        elif getattr(filho, "has_text_frame", False):
            t = filho.text_frame.text.strip()
            if t:
                partes.append(t)
        if len(partes) >= limite:
            break
    return " | ".join(partes[:limite])


def _tem_preenchimento(shape):
    """True quando a forma tem fundo sólido ou gradiente, e não apenas contorno."""
    try:
        return shape.fill.type in (1, 3, 4, 5)  # solid, gradient, background, pattern
    except (AttributeError, TypeError, ValueError):
        return False


def coletar(slide, com_imagens=False, largura=13.333, altura=7.5):
    """Objetos visíveis do slide, em coordenadas do slide.

    Grupo entra como uma caixa só. python-pptx devolve a posição dos filhos no
    sistema de coordenadas interno do grupo, que não bate com o do slide quando o
    grupo tem escala ou deslocamento. Usar a caixa do próprio grupo evita comparar
    coordenadas de mundos diferentes, que é como se inventa sobreposição.
    """
    area_slide = largura * altura
    itens = []
    for shape in slide.shapes:
        caixa = _caixa(shape)
        if caixa is None:
            continue
        x, y, w, h = caixa
        tipo_forma = getattr(shape, "shape_type", None)

        if tipo_forma == _GRUPO:
            rotulo = _texto_do_grupo(shape)
            if rotulo:
                itens.append((x, y, w, h, TIPO_GRUPO, rotulo[:42]))
        elif getattr(shape, "has_table", False):
            itens.append((x, y, w, h, TIPO_TABELA, ""))
        elif getattr(shape, "has_text_frame", False) and shape.text_frame.text.strip():
            itens.append((x, y, w, h, TIPO_TEXTO, shape.text_frame.text.strip()[:42]))
        elif com_imagens and tipo_forma == _IMAGEM:
            itens.append((x, y, w, h, TIPO_IMAGEM, getattr(shape, "name", "")[:42]))
        elif (tipo_forma == _AUTO and _tem_preenchimento(shape)
              and w * h <= area_slide * FRACAO_FUNDO and w > 0.12 and h > 0.12):
            # Card sem texto próprio. A largura e altura mínimas descartam fios e
            # barras de acento, que são decoração e não delimitam conteúdo.
            itens.append((x, y, w, h, TIPO_CAIXA, getattr(shape, "name", "")[:42]))
    return itens


def _contem(a, b, tol=0.03):
    """True quando a caixa `a` contém a `b`. Texto dentro de card é aninhamento,
    não sobreposição, e precisa ser distinguido do objeto que cruza a borda."""
    xa, ya, wa, ha = a[:4]
    xb, yb, wb, hb = b[:4]
    return (xb >= xa - tol and yb >= ya - tol
            and xb + wb <= xa + wa + tol and yb + hb <= ya + ha + tol)


def sobreposicoes(itens, folga, area_min):
    """Pares que se cruzam além da folga. `folga` absorve encosto proposital."""
    achados = []
    for a in range(len(itens)):
        for b in range(a + 1, len(itens)):
            ia, ib = itens[a], itens[b]
            if _contem(ia, ib) or _contem(ib, ia):
                continue
            xa, ya, wa, ha, ta, na = ia
            xb, yb, wb, hb, tb, nb = ib
            ox = min(xa + wa, xb + wb) - max(xa, xb)
            oy = min(ya + ha, yb + hb) - max(ya, yb)
            if ox > folga and oy > folga and ox * oy > area_min:
                achados.append((ox * oy, ta, na, tb, nb))
    return achados


def fora_da_margem(itens, largura, altura, margem, tolerancia):
    achados = []
    for x, y, w, h, tipo, nome in itens:
        lados = []
        if x < margem - tolerancia:
            lados.append(f"esquerda ({x:.2f})")
        if y < margem - tolerancia:
            lados.append(f"topo ({y:.2f})")
        if x + w > largura - margem + tolerancia:
            lados.append(f"direita ({x + w:.2f} de {largura:.2f})")
        if y + h > altura - margem + tolerancia:
            lados.append(f"base ({y + h:.2f} de {altura:.2f})")
        if lados:
            achados.append((tipo, nome, ", ".join(lados)))
    return achados


def _parse_slides(spec):
    """'3,7,12-15' -> {3, 7, 12, 13, 14, 15}. None quando não informado."""
    if not spec:
        return None
    alvo = set()
    for parte in spec.split(","):
        parte = parte.strip()
        if "-" in parte:
            ini, fim = parte.split("-", 1)
            alvo.update(range(int(ini), int(fim) + 1))
        elif parte:
            alvo.add(int(parte))
    return alvo


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("arquivo", help="caminho do .pptx")
    ap.add_argument(
        "--margem",
        type=float,
        default=0.0,
        help="margem exigida em polegadas. 0 (padrão) acusa só o que sai do slide; "
        "use o valor real do grid para exigir respiro, por exemplo 0.4",
    )
    ap.add_argument(
        "--folga",
        type=float,
        default=0.05,
        help="cruzamento tolerado em cada eixo, em polegadas (padrão 0.05). Absorve "
        "objeto encostado de propósito e arredondamento de EMU",
    )
    ap.add_argument(
        "--area-min",
        type=float,
        default=0.05,
        help="área mínima do cruzamento para virar achado, em pol2 (padrão 0.05)",
    )
    ap.add_argument(
        "--com-imagens",
        action="store_true",
        help="inclui imagens na comparação. Fora por padrão porque foto de fundo e "
        "grafismo de canto geram achado que não é defeito",
    )
    ap.add_argument("--slides", help="restringe a slides, ex.: 3,7,12-15")
    args = ap.parse_args()

    prs = Presentation(args.arquivo)
    largura = Emu(prs.slide_width).inches
    altura = Emu(prs.slide_height).inches
    alvo = _parse_slides(args.slides)

    n_sobrepostos = 0
    n_fora = 0

    for i, slide in enumerate(prs.slides, 1):
        if alvo and i not in alvo:
            continue
        itens = coletar(slide, com_imagens=args.com_imagens,
                        largura=largura, altura=altura)

        for area, ta, na, tb, nb in sobreposicoes(itens, args.folga, args.area_min):
            n_sobrepostos += 1
            print(f"slide {i:>3}  sobrepoe  {area:.2f} pol2  [{ta}] {na!r} x [{tb}] {nb!r}")

        for tipo, nome, lados in fora_da_margem(itens, largura, altura, args.margem, 0.02):
            n_fora += 1
            print(f"slide {i:>3}  fora      [{tipo}] {nome!r} -> {lados}")

    escopo = f"{len(alvo)} slides" if alvo else f"{len(prs.slides)} slides"
    print(
        f"\n{escopo}, slide de {largura:.2f} x {altura:.2f} pol, margem exigida "
        f"{args.margem:.2f} pol"
    )
    print(f"sobreposicoes: {n_sobrepostos}   fora da margem: {n_fora}")

    return 1 if (n_sobrepostos or n_fora) else 0


if __name__ == "__main__":
    sys.exit(main())
