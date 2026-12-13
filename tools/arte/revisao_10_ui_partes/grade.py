"""Grade de pixels do lote 10: lista de linhas com a cor em hex (ou None = transparente)."""
from itertools import product

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIAGONAIS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(q, x, y, cor):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        q[y][x] = cor


def get(q, x, y):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        return q[y][x]
    return None


def contorno(q, cor, diagonal=False):
    """Fecha a silhueta com 1 px de 'cor' por fora (4 vizinhos, ou 8 com diagonal)."""
    h, w = len(q), len(q[0])
    viz = list(VIZINHOS_4)
    if diagonal:
        viz += DIAGONAIS
    out = [r[:] for r in q]
    for y, x in product(range(h), range(w)):
        if q[y][x] is None and any(get(q, x + dx, y + dy) is not None for dx, dy in viz):
            out[y][x] = cor
    return out


def sombra_baixo(q, cor, linhas=1):
    """Sombra embaixo: copia a silhueta 'linhas' px para baixo onde estiver vazio."""
    out = [r[:] for r in q]
    h, w = len(q), len(q[0])
    for k, y, x in product(range(1, linhas + 1), range(h - 1, -1, -1), range(w)):
        if q[y][x] is not None and y + k < h and out[y + k][x] is None:
            out[y + k][x] = cor
    return out


def cola(dst, src, ox, oy):
    cheios = ((x, y, p) for y, r in enumerate(src) for x, p in enumerate(r) if p is not None)
    for x, y, p in cheios:
        put(dst, ox + x, oy + y, p)


def mascara(linhas):
    """Lista de strings ('#' = pixel) -> conjunto de (x, y)."""
    return {(x, y) for y, r in enumerate(linhas) for x, c in enumerate(r) if c == "#"}


def pinta(q, pts, cor, ox=0, oy=0):
    for (x, y) in pts:
        put(q, x + ox, y + oy, cor)


def borda_de(pts):
    return {(x, y) for (x, y) in pts
            if any((x + dx, y + dy) not in pts for dx, dy in VIZINHOS_4)}


def distintos(qs):
    return len({tuple(tuple(r) for r in q) for q in qs})
