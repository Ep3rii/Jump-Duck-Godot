"""Estandarte (16 quadros 16x48): pano vermelho com gaviao dourado balancando. Origem: centro de
CIMA (pende do suporte)."""
import math
from itertools import product

from torre_rei_partes.cores import MADEIRA, OURO, OURO_C, VERM, VERM_C
from torre_rei_partes.emblemas import EMBLEMA_PEQ
from torre_rei_partes.mascaras import N, borda_fora, mapa, pinta, relevo, vazio

W, H = 16, 48


def estandarte():
    pano = set()
    for y, x in product(range(3, 47), range(2, 14)):
        d = y - 41                       # rabo de andorinha (corte em V embaixo)
        if d > 0 and 8 - d <= x <= 7 + d:
            continue
        pano.add((x, y))
    trim = {(x, y) for x, y in pano if y in (5, 38)}
    emb = mapa(EMBLEMA_PEQ, 3, 17)
    return [_quadro_estandarte(pano, trim, emb, f) for f in range(N)]


def _quadro_estandarte(pano, trim, emb, f):
    fase = 2 * math.pi * f / N

    def dx(y):
        # metade de cima (com o emblema) parada; a de baixo balanca ate 2 px na ponta
        t = max(0.0, (y - 24) / 22.0)
        return round(2.0 * t * math.sin(fase - t * 1.5))

    qd = vazio(W, H)
    mov = {}
    for x, y in pano:
        mov[(x + dx(y), y)] = (x, y)
    mpano = set(mov)
    pinta(qd, borda_fora(mpano), VERM_C)
    relevo(qd, mpano, VERM)
    _dobras_e_barras(qd, mov, pano, trim)
    em = {(x + dx(y), y) for (x, y) in emb}
    pinta(qd, {p for p in borda_fora(em) if p in mpano}, VERM[2])
    relevo(qd, em, OURO)
    qd[18][8 + dx(18)] = VERM[2]                # olho
    _varao(qd)
    return qd


def _dobras_e_barras(qd, mov, pano, trim):
    # dobras do pano: uma luz e uma sombra verticais que seguem o balanco
    for (x, y), (ox, oy) in mov.items():
        if ox == 5 and qd[y][x] == VERM[1]:
            qd[y][x] = VERM[0]
        if ox == 10 and qd[y][x] == VERM[1]:
            qd[y][x] = VERM[2]
    for (x, y), (ox, oy) in mov.items():
        if (ox, oy) in trim and 2 < ox < 13:
            qd[y][x] = OURO[1] if oy == 5 else OURO[2]
        if oy in (4, 39) and 2 < ox < 13 and (ox, oy) in pano:
            qd[y][x] = OURO[0] if oy == 4 else OURO[1]


def _varao(qd):
    """Varao de madeira com pontas de ouro e os aneis prendendo o pano."""
    varao = {(x, 1) for x in range(2, 14)}
    pinta(qd, borda_fora(varao), VERM_C)
    for x, y in varao:
        qd[y][x] = MADEIRA[0] if x < 8 else MADEIRA[1]
    for x0 in (0, 14):
        bola = {(x0, 1), (x0 + 1, 1), (x0, 0), (x0 + 1, 0), (x0, 2), (x0 + 1, 2)}
        for x, y in bola:
            qd[y][x] = OURO_C
        qd[1][x0] = OURO[0] if x0 == 0 else OURO[1]
        qd[1][x0 + 1] = OURO[1] if x0 == 0 else OURO[2]
    for x in (4, 8, 11):
        qd[2][x] = OURO[1]
