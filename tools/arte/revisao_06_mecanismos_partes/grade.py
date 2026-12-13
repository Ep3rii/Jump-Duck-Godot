"""Grade de pixels (lista de linhas, None = transparente) e a camada com contorno de 1 px."""
from itertools import product

VIZINHOS_4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
VIZINHOS_DIAGONAIS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(g, x, y, cor):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = cor


def rect(g, x, y, w, h, cor):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(g, xx, yy, cor)


def camada(g, cheio, contorno=None, sem_baixo=False, sem_cima=False, diag=False):
    """cheio = {(x, y): cor}. Pinta o anel de contorno (4 vizinhos; 8 com diag) e depois o miolo.
    sem_baixo / sem_cima: nao fecha a linha de baixo / de cima (peca que entra no chao ou emenda)."""
    if contorno is not None and cheio:
        _anel(g, cheio, contorno, sem_baixo, sem_cima, diag)
    for (x, y), cor in cheio.items():
        put(g, x, y, cor)


def _anel(g, cheio, contorno, sem_baixo, sem_cima, diag):
    ys = [p[1] for p in cheio]
    fundo, topo = max(ys), min(ys)
    viz = VIZINHOS_4 + (VIZINHOS_DIAGONAIS if diag else [])
    for (x, y), (dx, dy) in product(list(cheio), viz):
        p = (x + dx, y + dy)
        if p in cheio:
            continue
        if sem_baixo and dy == 1 and y == fundo:
            continue
        if sem_cima and dy == -1 and y == topo:
            continue
        put(g, p[0], p[1], contorno)


def copia(g):
    return [list(r) for r in g]


def lerp(a, b, t):
    return a + (b - a) * t
