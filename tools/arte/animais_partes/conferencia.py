"""Conferencia das tiras: paleta Endesga 32, alfa cheio, nenhum pixel solto, pes no chao."""
from itertools import product

from animais_partes.mapa import VIZ4
from pixelkit.paleta import ENDESGA32

PAL = set(tuple(c) for c in ENDESGA32)


def _erros_do_quadro(i, q):
    erros = []
    for y, x in product(range(q.h), range(q.w)):
        c = q.px[y][x]
        if c is None:
            continue
        if tuple(c[:3]) not in PAL or c[3] != 255:
            erros.append("q%d (%d,%d) cor fora da paleta %s" % (i, x, y, c))
        if not any(q.get(x + dx, y + dy) is not None for dx, dy in VIZ4):
            erros.append("q%d (%d,%d) pixel solto" % (i, x, y))
    if not any(q.px[q.h - 1][x] is not None for x in range(q.w)):
        erros.append("q%d nao pisa na ultima linha" % i)
    return erros


def confere(nome, qs):
    """So cores da Endesga 32, nada semitransparente, nenhum pixel solto, pes na ultima linha."""
    erros = []
    for i, q in enumerate(qs):
        erros += _erros_do_quadro(i, q)
    return erros


def distintos(qs):
    return len(set(tuple(tuple(r) for r in q.px) for q in qs))
