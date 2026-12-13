"""Cauda em leque do gaviao chefe (3 penas, ponta para a esquerda) e o detalhe dela, reto ou
na pose girada."""
import math
from itertools import product

from chefes_partes.desenho import vazio
from chefes_partes.gaviao_cores import G_CAUDA_COR, G_CAUDA_MEIO, G_CONT_DENTRO, G_LUZ


def cauda_leque(d, x0, y0, nivel, compr=11):
    """Com dano perde penas: a de cima vira um toco (1+) e a de baixo encurta (4)."""
    if nivel < 1:
        d.rect(x0 + 2, y0, compr - 2, 3, G_CAUDA_COR, "cauda")
    else:  # pena de cima arrancada: so um toco
        d.rect(x0 + 7, y0 + 1, compr - 7, 2, G_CAUDA_COR, "cauda")
    d.rect(x0, y0 + 3, compr, 3, G_CAUDA_COR, "cauda")
    if nivel < 4:
        d.rect(x0 + 2, y0 + 6, compr - 2, 3, G_CAUDA_COR, "cauda")
    else:
        d.rect(x0 + 5, y0 + 6, compr - 5, 3, G_CAUDA_COR, "cauda")


def _primeiro_miolo(cv, y, x0, compr):
    """1a coluna (da esquerda) da linha y com miolo de pena."""
    for x in range(x0, x0 + compr):
        if cv.part[y][x] == "cauda" and cv.px[y][x] in (G_CAUDA_COR, G_CAUDA_MEIO):
            return x
    return None


def cauda_det(cv, x0, y0, compr=11):
    """Linhas entre as penas, risca do meio e ponta clara (o 1o miolo de cada linha)."""
    linhas = ((y0 + 3, G_CONT_DENTRO), (y0 + 6, G_CONT_DENTRO), (y0 + 4, G_CAUDA_MEIO))
    for x, (y, c) in product(range(x0, x0 + compr), linhas):
        if cv.part[y][x] == "cauda" and cv.px[y][x] == G_CAUDA_COR and not vazio(cv, x - 1, y):
            cv.px[y][x] = c
    for y in range(y0, y0 + 9):
        x = _primeiro_miolo(cv, y, x0, compr)
        if x is not None:
            cv.px[y][x] = G_LUZ


def cauda_det_girada(cv, volta, x0, y0, nivel):
    """cauda_det para a pose girada: decide cada pixel pela posicao dele no desenho de origem."""
    inicio = {0: 2 if nivel < 1 else 7, 1: 0, 2: 2 if nivel < 4 else 5}  # 1a coluna de cada pena
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.part[y][x] != "cauda" or cv.px[y][x] != G_CAUDA_COR:
            continue
        ox, oy = volta(x + 0.5, y + 0.5)
        r = int(math.floor(oy)) - y0
        if r in (3, 6):
            cv.px[y][x] = G_CONT_DENTRO
        elif 0 <= r <= 8 and ox - x0 < inicio[r // 3] + 2.2:
            cv.px[y][x] = G_LUZ
        elif r == 4:
            cv.px[y][x] = G_CAUDA_MEIO
