"""Utilidades de grade do lote 5: deslocar e trocar a paleta (levando as partes junto), escala
vertical e bolhinhas de ar."""
import math
from itertools import product

from chefes_partes.desenho import remendo
from pixelkit.canvas import Canvas
from revisao_05_chefes_partes.cores import AZUL_ESC, BRANCO, CIANO


def pixels(cv):
    """(y, x) de todo o quadro, linha por linha."""
    return product(range(cv.h), range(cv.w))


def desloca(cv, dx, dy):
    out = Canvas(cv.w, cv.h)
    for y, x in pixels(cv):
        c = cv.px[y][x]
        if c is not None and cv.inside(x + dx, y + dy):
            out.px[y + dy][x + dx] = c
            out.part[y + dy][x + dx] = cv.part[y][x]
    return out


def troca_paleta(cv, mapa):
    """Troca de paleta (um passo so: cada cor original -> a nova)."""
    out = Canvas(cv.w, cv.h)
    for y, x in pixels(cv):
        c = cv.px[y][x]
        out.px[y][x] = mapa.get(c, c) if c is not None else None
        out.part[y][x] = cv.part[y][x]
    return out


def bolha(cv, x, y, grande=False):
    """Bolhinha de ar (miolo ciano e brilho branco, contorno 124e89) so em casas vazias."""
    if grande:
        pts = {(x, y): BRANCO, (x + 1, y): CIANO, (x, y + 1): CIANO, (x + 1, y + 1): CIANO}
    else:
        pts = {(x, y): BRANCO}
    if all(cv.inside(px, py) for px, py in pts):
        remendo(cv, pts, AZUL_ESC, por_cima=False)


def escala_v(cv, ym, sy):
    """Escala vertical (vizinho mais proximo) em volta da linha ym; sy < 0 vira de ponta-cabeca."""
    out = Canvas(cv.w, cv.h)
    if abs(sy) < 0.12:
        sy = 0.12 if sy >= 0 else -0.12
    for y in range(cv.h):
        sy_i = int(math.floor(ym + (y + 0.5 - ym) / sy))
        if 0 <= sy_i < cv.h:
            out.px[y][:] = cv.px[sy_i][:cv.w]
    return out
