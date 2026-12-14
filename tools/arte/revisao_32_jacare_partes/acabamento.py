"""Luz, contorno e escamas do jacare (depois das partes, antes do rosto)."""
from itertools import product

from revisao_32_jacare_partes.cores import GARGANTA, JV, JV_ESC, JV_L, JV_S, PARTES_VERDES
from revisao_32_jacare_partes.medidas import H, W
from revisao_32_jacare_partes.pixels import pinta_se, topo

_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# fileiras de escamas do dorso: (linhas abaixo do topo, fase de 3 colunas)
FILEIRAS_DORSO = ((3, 0), (4, 1), (7, 2))


def luz(cv):
    """Tom de luz nas 2 linhas de cima de cada coluna verde (luz de cima)."""
    for x in range(W):
        _luz_da_coluna(cv, x)


def _luz_da_coluna(cv, x):
    vistos = 0
    for y in range(H):
        parte = cv.part[y][x]
        verde = parte in ("corpo", "cabeca")
        if verde and vistos in (1, 2) and cv.px[y][x] == JV:
            cv.px[y][x] = JV_L
        if verde:
            vistos += 1
        elif parte == "boca" or cv.px[y][x] is None:
            vistos = 0  # depois do vao da boca (escuro ou vazado) a mandibula ganha luz


def contorno(cv):
    borda = [(x, y) for y, x in product(range(H), range(W))
             if cv.px[y][x] is not None and _na_borda(cv, x, y)]
    for x, y in borda:
        cv.px[y][x] = GARGANTA if cv.part[y][x] == "boca" else JV_ESC


def _cheio(cv, x, y):
    return 0 <= x < W and 0 <= y < H and cv.px[y][x] is not None


def _na_borda(cv, x, y):
    if not all(_cheio(cv, x + dx, y + dy) for dx, dy in _V4):
        return True
    p = cv.part[y][x]
    viz = [cv.part[y + dy][x + dx] for dx, dy in _V4]
    if p in PARTES_VERDES and "boca" in viz:
        return True  # labio
    return p == "pata" and "corpo" in viz[2:3] + viz[0:2]  # pata separada do corpo


def escamas(cv, p):
    """Fileiras de escamas escuras no dorso e no flanco (de 3 em 3 colunas, alternadas)."""
    for x in range(32 - p.corpo_dx, 56 - p.corpo_dx):
        t = topo(cv, x, ("corpo",))
        if t >= H:
            continue
        xr = x + p.corpo_dx
        for dy in [dy for dy, fase in FILEIRAS_DORSO if (xr + fase) % 3 == 0]:
            pinta_se(cv, x, t + dy, JV_S, (JV, JV_L))
    for x in range(8 - p.corpo_dx, 30 - p.corpo_dx):
        t = topo(cv, x, ("corpo",))
        if t < H and (x + p.corpo_dx) % 3 == 1:
            pinta_se(cv, x, t + 2, JV_S, (JV, JV_L))
