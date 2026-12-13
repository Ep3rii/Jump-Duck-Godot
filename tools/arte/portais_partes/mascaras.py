"""Mascaras dos portais: conjuntos de pixels (x, y) das formas basicas."""
import math
from itertools import product


def retangulo(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def elipse(cx, cy, rx, ry):
    m = set()
    faixa_y = range(int(cy - ry) - 1, int(cy + ry) + 2)
    faixa_x = range(int(cx - rx) - 1, int(cx + rx) + 2)
    for y, x in product(faixa_y, faixa_x):
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
            m.add((x, y))
    return m


def _cortes_da_linha(pts, yc):
    """Onde a linha horizontal yc corta as arestas do poligono (x crescente)."""
    xs = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        if (y0 <= yc < y1) or (y1 <= yc < y0):
            xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    return xs


def poligono(pts):
    m = set()
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = _cortes_da_linha(pts, y + 0.5)
        for a, b in zip(xs[::2], xs[1::2]):
            m.update((x, y) for x in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1))
    return m


def arco(x0, x1, ytop, ybot, ry=None):
    """Retangulo de x0..x1 com o topo em meia elipse (ry = altura da curva)."""
    rx = (x1 - x0 + 1) / 2.0
    cx = x0 + rx - 0.5
    ry = ry or rx
    cy = ytop + ry - 0.5
    m = set()
    for y, x in product(range(ytop, ybot + 1), range(x0, x1 + 1)):
        if y >= cy or ((x - cx) / rx) ** 2 + ((y - cy) / (ry + 0.3)) ** 2 <= 1.0:
            m.add((x, y))
    return m


def linha(x0, y0, x1, y1):
    m = set()
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        m.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return m


def grossa(pts, r):
    """Linha grossa ao longo dos pontos (r = meia largura)."""
    m = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for (x, y) in linha(x0, y0, x1, y1):
            m |= elipse(x, y, r + 0.01, r + 0.01) if r >= 1 else {(x, y)}
    return m


def desloca(m, dx, dy=0):
    return {(x + dx, y + dy) for (x, y) in m}
