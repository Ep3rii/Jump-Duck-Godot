"""Utilidades da grade 16x16 [y][x] (None = vazio): pontos, contorno, copia, tinta, deslocamento."""
from revisao_01_pato_partes.cores import S, V4


def nova_grade():
    return [[None] * S for _ in range(S)]


def dentro(x, y):
    return 0 <= x < S and 0 <= y < S


def poe(g, x, y, cor):
    if dentro(x, y):
        g[y][x] = cor


def celulas_cheias(g):
    """(x, y) de todo pixel pintado, linha a linha."""
    return [(x, y) for y in range(S) for x in range(S) if g[y][x] is not None]


def vizinhos_vazios(g, x, y, viz=V4):
    return [(x + dx, y + dy) for dx, dy in viz if dentro(x + dx, y + dy) and g[y + dy][x + dx] is None]


def linha(x0, y0, x1, y1):
    pts, dx, dy = [], abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def contorna(g, cor, viz=V4):
    alvo = set()
    for x, y in celulas_cheias(g):
        alvo.update(vizinhos_vazios(g, x, y, viz))
    for x, y in alvo:
        g[y][x] = cor


def copia(g):
    return [list(r) for r in g]


def tinge(g, mapa):
    return [[mapa.get(px, px) if px is not None else None for px in r] for r in g]


def desloca(g, dx, dy):
    out = nova_grade()
    for x, y in celulas_cheias(g):
        if dentro(x + dx, y + dy):
            out[y + dy][x + dx] = g[y][x]
    return out


def pinta(g, pts):
    out = copia(g)
    for x, y, cor in pts:
        poe(out, x, y, cor)
    return out


def mapa_pts(x0, y0, linhas, cores):
    """Desenho em texto -> lista de pontos (x, y, cor). '.' = nada."""
    return [(x0 + i, y0 + j, cores[ch]) for j, s in enumerate(linhas) for i, ch in enumerate(s)
            if ch != "."]
