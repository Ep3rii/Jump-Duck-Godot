"""Operacoes nos quadros 16x16 do pato (Canvas): copiar, mover um retangulo, tingir, achar o
topo da cabeca e o olho, piscar, tapar furos, contar desenhos distintos e montar a tira."""
from itertools import product

from pixelkit.canvas import Canvas
from pato16_partes.cores import CONT, OLHO, SOMBRA, VIZ4


def copia(cv):
    out = Canvas(cv.w, cv.h)
    for y, x in product(range(cv.h), range(cv.w)):
        out.px[y][x] = cv.px[y][x]
    return out


def move(cv, x0, x1, y0, y1, dx, dy):
    """Move os pixels do retangulo [x0, x1) x [y0, y1) por (dx, dy) (16x16)."""
    out = copia(cv)
    pts = [(x, y, cv.px[y][x]) for y in range(y0, y1) for x in range(x0, x1) if cv.px[y][x] is not None]
    for x, y, _ in pts:
        out.px[y][x] = None
    for x, y, c in pts:
        if 0 <= x + dx < cv.w and 0 <= y + dy < cv.h:
            out.px[y + dy][x + dx] = c
    return out


def tinge(cv, mapa):
    out = copia(cv)
    for y, x in product(range(16), range(16)):
        c = out.px[y][x]
        if c is not None:
            out.px[y][x] = mapa.get(c, c)
    return out


def topo_cabeca(cv):
    return min(y for y in range(cv.h) if any(cv.px[y][x] is not None for x in range(8, 13)))


def olhos16(cv):
    """Pixels do olho (cor OLHO) no quadro ja acabado."""
    return [(x, y) for y in range(16) for x in range(16) if cv.px[y][x] == OLHO]


def piscando(cv):
    out = copia(cv)
    for x, y in olhos16(cv):
        out.px[y][x] = SOMBRA  # palpebra (c0cbdc da paleta)
    return out


def _vazios_de_fora(cv, x, y, fora):
    return [(x + dx, y + dy) for dx, dy in VIZ4
            if 0 <= x + dx < cv.w and 0 <= y + dy < cv.h and (x + dx, y + dy) not in fora
            and cv.px[y + dy][x + dx] is None]


def tapa_furos(cv, cor=None):
    """Pixel transparente que nao se liga a borda do quadro e furo: leva a cor do vizinho."""
    fora = set()
    pilha = [(x, y) for y in range(cv.h) for x in range(cv.w)
             if (x in (0, cv.w - 1) or y in (0, cv.h - 1)) and cv.px[y][x] is None]
    fora.update(pilha)
    while pilha:
        x, y = pilha.pop()
        for p in _vazios_de_fora(cv, x, y, fora):
            fora.add(p)
            pilha.append(p)
    furos = [(x, y) for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is None and (x, y) not in fora]
    for x, y in furos:
        viz = [cv.px[y + dy][x + dx] for dx, dy in VIZ4 if 0 <= x + dx < cv.w and 0 <= y + dy < cv.h]
        viz = [v for v in viz if v is not None]
        cv.px[y][x] = cor or (max(set(viz), key=viz.count) if viz else CONT)
    return len(furos)


def distintos(qs):
    vistos = []
    for q in qs:
        k = tuple(tuple(r) for r in q.px)
        if k not in vistos:
            vistos.append(k)
    return len(vistos)


def tira(qs):
    cv = Canvas(16 * len(qs), 16)
    for i, q in enumerate(qs):
        cv.blit(q, i * 16, 0)
    return cv
