"""Conferencia das tiras da rabada e da onda: so Endesga 32, 16 desenhos distintos por linha,
nenhum pixel solto e (no jacare) nada encostado na borda do quadro."""
from itertools import product

from pixelkit.paleta import ENDESGA32

PAL = {tuple(c) for c in ENDESGA32}
DISTINTOS_POR_LINHA = 16
_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def confere_tira(nome, linhas, borda_livre):
    """Problemas da tira 'nome' (lista de linhas de Canvas); borda_livre = nada na beirada."""
    probs = []
    for d, linha in enumerate(linhas):
        assin = {tuple(tuple(r) for r in cv.px) for cv in linha}
        if len(assin) < DISTINTOS_POR_LINHA:
            probs.append("%s linha %d: %d distintos" % (nome, d, len(assin)))
        for q, cv in enumerate(linha):
            probs += ["%s linha %d q%d: %s" % (nome, d, q, pr) for pr in _problemas(cv, borda_livre)]
    return probs


def _problemas(cv, borda_livre):
    probs = []
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c is None:
            continue
        if tuple(c[:3]) not in PAL:
            probs.append("cor fora %s em %d,%d" % (c, x, y))
        if not any(_cheio(cv, x + ex, y + ey) for ex, ey in _V4):
            probs.append("pixel solto em %d,%d" % (x, y))
        if borda_livre and (x in (0, cv.w - 1) or y in (0, cv.h - 1)):
            probs.append("encosta na borda em %d,%d" % (x, y))
    return probs


def _cheio(cv, x, y):
    return 0 <= x < cv.w and 0 <= y < cv.h and cv.px[y][x] is not None
