"""Formas organicas: raiz em curva (bezier com raio variavel) e o sombreado da madeira."""
from itertools import product

from revisao_22_brejo_mangue_partes.cores import CASCA, CONT, LUZ, SOMBRA

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def bezier(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y, t))
    return out


def _marca_disco(mask, x, y, r):
    for dy, dx in product(range(-3, 4), range(-3, 4)):
        if dx * dx + dy * dy <= r * r + 0.3:
            mask.add((int(round(x + dx)), int(round(y + dy))))


def silhueta_raiz(mask, p0, p1, p2, r0, r1):
    """Marca na mascara (set de (x, y)) uma raiz em curva com raio r0 no comeco e r1 no fim."""
    for x, y, t in bezier(p0, p1, p2, 60):
        _marca_disco(mask, x, y, r0 + (r1 - r0) * t)


def _cor_da_madeira(dentro, x, y, salt):
    if (x - 1, y) not in dentro:
        return LUZ
    if (x - 2, y) not in dentro:
        return CASCA
    if (x + 1, y) not in dentro:
        return SOMBRA
    return CASCA if (x * 7 + y * 3 + salt) % 9 else SOMBRA


def _contorno_fora(g, dentro, x, y, w, h):
    for dx, dy in VIZINHOS_4:
        n = (x + dx, y + dy)
        if 0 <= n[0] < w and 0 <= n[1] < h and n not in dentro and g[n[1]][n[0]] is None:
            g[n[1]][n[0]] = CONT


def sombreia(g, mask, w, h, salt=0):
    """Pinta a mascara: casca no meio, luz do lado esquerdo (a luz vem da esquerda), sombra do
    lado direito e sulcos; depois o contorno de madeira por fora (4 vizinhos)."""
    dentro = {(x, y) for (x, y) in mask if 0 <= x < w and 0 <= y < h}
    for (x, y) in dentro:
        g[y][x] = _cor_da_madeira(dentro, x, y, salt)
    for (x, y) in dentro:
        _contorno_fora(g, dentro, x, y, w, h)
    return dentro
