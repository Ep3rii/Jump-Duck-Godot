"""Grades de quadro do lote 4 (linhas de cores RGBA, None = transparente) e utilidades."""
from itertools import product

from revisao_04_decoracao_partes.cores import V4, c


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def copia(g):
    return [row[:] for row in g]


def de_canvas2(cv):
    """Canvas de cenario.py (grade de 32: ampliacao 2x exata) -> grade 1:1."""
    return [[(tuple(cv.px[2 * y][2 * x]) if cv.px[2 * y][2 * x] is not None else None)
             for x in range(cv.w // 2)] for y in range(cv.h // 2)]


def corta(g, x0, w):
    return [row[x0:x0 + w] for row in g]


def de_hex(q):
    return [[(c(p) if p else None) for p in row] for row in q]


def _vizinho_vazio(g, x, y, w, h):
    return any(not (0 <= x + dx < w and 0 <= y + dy < h) or g[y + dy][x + dx] is None
               for dx, dy in V4)


def anel(g):
    """Pixels opacos da beirada (vizinho em 4-viz. vazio ou fora do quadro)."""
    h, w = len(g), len(g[0])
    return [(x, y) for y, x in product(range(h), range(w))
            if g[y][x] is not None and _vizinho_vazio(g, x, y, w, h)]


def anel_para(g, cor, so=None):
    """Repinta a beirada externa com 'cor' (so as cores de 'so', se dado)."""
    for x, y in anel(g):
        if so is None or g[y][x] in so:
            g[y][x] = cor
    return g


def chave(qd):
    return tuple(tuple(r) for r in qd)


def distintos(qs):
    return len({chave(q) for q in qs})
