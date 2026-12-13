"""Efeitos em volta do jacare gigante: estrelas de tontura, barriga aparecendo ao rolar,
pingos e marola."""
import math

from chefes_partes.desenho import estrela
from chefes_partes.jacare_cores import BARRIGA, CONT_ESTRELA, CURATIVO, ESCAMA, PINGO, PINGO_LUZ
from revisao_05_chefes_partes.cores import JH, JV, JV_L, JW


def estrelas_jac(cv, cx, cy, raio, angs, ry=None):
    ry = raio * 0.6 if ry is None else ry
    for an in angs:
        x = cx + int(round(raio * math.cos(an)))
        y = cy + int(round(ry * math.sin(an)))
        if 1 <= x < JW - 1 and 1 <= y < JH - 1:
            estrela(cv, x, y, contorno=CONT_ESTRELA)


def barriga_rola(cv, frac):
    """Pinta de barriga (com as placas da barriga em e4a672) a fracao 'frac' de baixo do miolo
    verde de cada coluna: o jacare rolando mostra a barriga."""
    if frac <= 0:
        return
    verdes = (JV, JV_L, ESCAMA)
    for x in range(cv.w):
        ys = [y for y in range(cv.h) if cv.px[y][x] in verdes + (BARRIGA,)]
        if not ys:
            continue
        y0, y1 = min(ys), max(ys)
        lim = y1 - int(round((y1 - y0 + 1) * frac)) + 1
        for y in [y for y in range(max(lim, y0), y1 + 1) if cv.px[y][x] in verdes or cv.px[y][x] == BARRIGA]:
            cv.px[y][x] = CURATIVO if x % 4 == 0 else BARRIGA


def pingo_solto(cv, x, y):
    """Pingo de 2 px (branco em cima, ciano embaixo) so onde as duas casas estao vazias."""
    if 0 <= y < JH - 1 and cv.px[y][x] is None and cv.px[y + 1][x] is None:
        cv.set(x, y, PINGO_LUZ)
        cv.set(x, y + 1, PINGO)
