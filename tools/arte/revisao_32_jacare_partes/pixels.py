"""Acesso aos pixels do quadro do jacare (Canvas com 'part' = nome da parte de cada pixel)."""
from itertools import product

from pixelkit.canvas import Canvas
from revisao_32_jacare_partes.cores import JV
from revisao_32_jacare_partes.medidas import H, W


def poe(cv, x, y, c, parte=None):
    """Pinta o pixel e grava a parte (dentro do quadro)."""
    if 0 <= x < W and 0 <= y < H:
        cv.px[y][x] = c
        cv.part[y][x] = parte


def coluna(cv, x, y0, y1, parte, cor=JV):
    for y in range(y0, y1 + 1):
        poe(cv, x, y, cor, parte)


def pinta(cv, x, y, c):
    """Troca a cor de um pixel ja desenhado (vazio fica vazio)."""
    if 0 <= x < W and 0 <= y < H and cv.px[y][x] is not None:
        cv.px[y][x] = c


def pinta_se(cv, x, y, c, so):
    """Troca a cor so se o pixel tem uma das cores de 'so'."""
    if 0 <= x < W and 0 <= y < H and cv.px[y][x] in so:
        cv.px[y][x] = c


def topo(cv, x, partes=("corpo", "cabeca")):
    """Primeira linha da coluna x com uma das partes (H se nao tem)."""
    for y in range(H):
        if cv.part[y][x] in partes:
            return y
    return H


def inclina(cv, p):
    """Salto: cada coluna sobe/desce p.sh(x)."""
    if not p.inclina:
        return cv
    out = Canvas(W, H)
    for x, y in product(range(W), range(H)):
        d = p.sh(x)
        if cv.px[y][x] is not None and 0 <= y + d < H:
            out.px[y + d][x] = cv.px[y][x]
            out.part[y + d][x] = cv.part[y][x]
    return out


def desloca(cv, dx, dy=0):
    if not dx and not dy:
        return cv
    out = Canvas(W, H)
    for y, x in product(range(H), range(W)):
        if cv.px[y][x] is not None and 0 <= x + dx < W and 0 <= y + dy < H:
            out.px[y + dy][x + dx] = cv.px[y][x]
            out.part[y + dy][x + dx] = cv.part[y][x]
    return out


def dentro(x, y):
    """Efeitos ficam a 1 px da borda do quadro (nada encosta na borda: nada sai cortado)."""
    return 1 <= x < W - 1 and 1 <= y < H - 1


def livre(cv, pts):
    return all(dentro(x, y) and cv.px[y][x] is None for x, y in pts)
