"""Bico (fechado, aberto, entreaberto, para baixo) e olho (16 expressoes) do pato."""
from revisao_01_pato_partes.cores import A, BOCA, D, E, F, G, OLHO
from revisao_01_pato_partes.grade16 import dentro, vizinhos_vazios

# expressoes de pontos fixos: (dx, dy, cor) em volta do olho (ex, ey), na ordem de desenho
OLHOS_FIXOS = {
    "o": [(0, 0, OLHO)],
    "p": [(0, 0, A), (-1, 0, A)],                       # piscando: palpebra fechada de 2 px
    "meio": [(0, 0, OLHO), (-1, 0, A), (0, -1, A)],     # a palpebra desce e cobre metade
    "fechado": [(-1, 0, A), (0, 0, A)],                 # apertado de dor
    "dor": [(-1, 0, A), (0, 0, A), (1, -1, A)],         # apertado com a ruga em cima
    "bravo": [(0, 0, OLHO), (-1, -1, A), (0, -1, A)],   # sobrancelha franzida
    "esforco": [(-1, 0, A), (0, 0, A), (-1, -1, A)],    # olho apertado de forca
    "arregalado": [(0, 0, OLHO), (-1, -2, A), (0, -2, A)],
    "feliz": [(-1, 0, A), (0, -1, A), (1, 0, A)],       # ^
}
# olho rodando (tonto): a pupila anda num quadrado de 2x2
FASES_RODA = ((0, 0), (0, 1), (-1, 1), (-1, 0))


def _miolo_do_bico(hxo, y, tipo):
    if tipo == "f":       # fechado
        return [(hxo + i, y, E) for i in range(3)] + [(hxo + i, y + 1, F) for i in range(3)]
    if tipo == "a":       # aberto (grasnando)
        return [(hxo + i, y - 1, E) for i in range(3)] + [(hxo + 1, y, BOCA), (hxo + 2, y, BOCA)] + \
               [(hxo, y, F), (hxo, y + 1, F), (hxo + 1, y + 1, F)]
    if tipo == "m":       # entreaberto
        return [(hxo + i, y, E) for i in range(3)] + [(hxo, y + 1, F), (hxo + 1, y + 1, F)] + \
               [(hxo + 2, y + 1, BOCA)]
    if tipo == "baixo":   # apontando para baixo (cabeca abaixada, pegando algo)
        return [(hxo, y, E), (hxo + 1, y, E), (hxo, y + 1, F), (hxo + 1, y + 1, F), (hxo + 1, y + 2, F)]
    return None


def bico(g, hxo, ht0, tipo):
    """hxo: coluna do contorno da frente da cabeca; ht0: linha do contorno de cima da cabeca."""
    miolo = _miolo_do_bico(hxo, ht0 + 4, tipo)
    if miolo is None:
        return
    pts = set()
    for x, yy, cor in miolo:
        if dentro(x, yy):
            g[yy][x] = cor
            pts.add((x, yy))
    for x, yy in pts:
        for nx, ny in vizinhos_vazios(g, x, yy):
            g[ny][nx] = A if nx == hxo else D


def _pontos_do_olho(tipo, fase):
    if tipo == "x":
        return [pt for d in range(3) for pt in ((-1 + d, -1 + d, A), (1 - d, -1 + d, A))]
    if tipo == "roda":
        dx, dy = FASES_RODA[fase % 4]
        return [(dx, dy, OLHO), (-1 - dx, 1 - dy, G)]
    return OLHOS_FIXOS.get(tipo, [])


def olho(g, ex, ey, tipo, fase=0):
    # o olho so pinta por cima do miolo ja desenhado (nunca fora da cabeca)
    for dx, dy, cor in _pontos_do_olho(tipo, fase):
        x, y = ex + dx, ey + dy
        if dentro(x, y) and g[y][x] is not None:
            g[y][x] = cor
