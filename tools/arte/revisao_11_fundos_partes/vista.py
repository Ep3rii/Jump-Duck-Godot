"""Vista da janela da torre, um quadro por andar (0 a 4), e a conferencia da faixa que rola."""
import math

from revisao_11_fundos_partes.cores import c
from revisao_11_fundos_partes.grade import Grade
from revisao_11_fundos_partes.vista_formas import (NUVEM, NUVEM_S, VERDE, VERDE_C, VERDE_E,
                                                   VERDE_L, VH, VW, arvore, mar_de_nuvens,
                                                   morro, nuvem_faixa, serra)

# faixa (y0, y1) de cada andar que emenda na horizontal e o codigo rola (parallax/janela_vista.gd JANELA_FAIXA)
FAIXAS = [(5, 10), (9, 14), (13, 19), (9, 12), (11, 13)]


def _andar_0(g):
    nuvem_faixa(g, 5, [
        "...............##.......",
        ".............######.....",
        "...........##########...",
        "............ssssssss....",
    ])
    serra(g, [(-2, 26), (4, 19), (10, 25), (16, 17), (25, 26)], 30, neve_min=19)
    alt = [26 + int(round(1.5 * math.sin(x * 0.5) + math.sin(x * 0.23 + 1))) for x in range(VW)]
    morro(g, alt, VERDE)
    for x, y in ((3, alt[3]), (4, alt[4]), (17, alt[17]), (18, alt[18])):
        g.put(x, y, VERDE_E)
        g.put(x, y - 1, VERDE_E)
    alt2 = [33 - int(round(3.2 * math.sin((x - 1) / 23.0 * math.pi))) for x in range(VW)]
    morro(g, alt2, VERDE_E, crista=VERDE, contorno=VERDE_C)
    arvore(g, 17, alt2[17] - 4)


def _casinha(g, alt, bx):
    """Casinha bem ao longe (como em colinas_longe)."""
    base = max(alt[bx:bx + 4]) + 1
    for x in range(bx, bx + 4):
        for y in range(base - 2, base):
            g.put(x, y, c("e8b796") if x < bx + 3 else c("c28569"))
    for x in range(bx - 1, bx + 5):
        g.put(x, base - 3, c("a22633"))
    g.put(bx + 1, base - 1, c("3e2731"))


def _andar_1(g):
    nuvem_faixa(g, 9, [
        "....##..................",
        "..######.......###......",
        ".#########...######.....",
        "..sssssss.....ssss......",
    ])
    serra(g, [(-2, 34), (5, 27), (11, 33), (17, 25), (25, 34)], 37, neve_min=27)
    alt = [35 + int(round(1.2 * math.sin(x * 0.45 + 0.5))) for x in range(VW)]
    morro(g, alt, VERDE)
    _casinha(g, alt, 14)
    for x in (4, 5, 8, 20, 21):
        g.put(x, alt[x], VERDE_E)
    alt2 = [40 - int(round(1.6 * math.sin(x / 23.0 * math.pi * 1.5 + 0.3))) for x in range(VW)]
    morro(g, alt2, VERDE_E, crista=VERDE, contorno=VERDE_C)


def _andar_2(g):
    nuvem_faixa(g, 13, [
        "..........###...........",
        "........#######.........",
        "#.....###########......#",
        "##..#############s....##",
        "ss..sssssssssssss.....ss",
        "....................ss..",
    ])
    serra(g, [(-3, 40), (3, 34), (8, 38), (14, 32), (20, 37), (27, 41)], 42, neve_min=34)
    alt = [39 + (x % 5 == 0) for x in range(VW)]
    morro(g, alt, VERDE)
    for x in range(VW):
        g.put(x, 39, VERDE_L if x % 7 else VERDE)


def _andar_3(g):
    nuvem_faixa(g, 9, [
        "................#####...",
        "..............#########.",
        "...............sssssss..",
    ])
    # cumes nevados furando o mar de nuvens
    serra(g, [(-1, 33), (5, 20), (10, 29), (16, 23), (23, 33)], 34, neve_min=23)
    mar_de_nuvens(g, 28)


def _andar_4(g):
    nuvem_faixa(g, 11, [
        ".##..........#######....",
        "..s.............sss.....",
    ])
    serra(g, [(12, 38), (17, 29), (23, 38)], 38, neve_min=29)
    mar_de_nuvens(g, 34)


ANDARES = {0: _andar_0, 1: _andar_1, 2: _andar_2, 3: _andar_3}  # qualquer outro: o do alto


def vista(andar):
    g = Grade(VW, VH)
    ANDARES.get(andar, _andar_4)(g)
    return g


def _primeiro_fora_da_nuvem(g, y):
    return next((x for x in range(VW) if g.get(x, y) not in (None, NUVEM, NUVEM_S)), None)


def _confere_linha(msgs, a, g, y):
    esq, dir_ = g.get(0, y), g.get(VW - 1, y)
    # ok se a coluna 0 e a 23 nao criam degrau (mesma cor ou ambas vazias)
    if (esq is None) != (dir_ is None):
        msgs.append("andar %d linha %d: borda nao emenda" % (a, y))
    x = _primeiro_fora_da_nuvem(g, y)
    if x is not None:
        msgs.append("andar %d linha %d: so nuvem pode rolar (x %d)" % (a, y, x))


def confere_faixas(quadros):
    """A faixa de rolagem de cada andar emenda na horizontal (o codigo a desloca com volta)."""
    msgs = []
    for a, (y0, y1) in enumerate(FAIXAS):
        g = quadros[a]
        for y in range(y0, y1):
            _confere_linha(msgs, a, g, y)
        x = next((x for x in range(VW)
                  if g.get(x, y0 - 1) is not None or g.get(x, y1) is not None), None)
        if x is not None:
            msgs.append("andar %d: a faixa corta um desenho na borda (x %d)" % (a, x))
    return msgs
