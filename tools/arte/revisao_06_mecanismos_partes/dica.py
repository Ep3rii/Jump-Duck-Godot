"""dica.png: placa de dica 16x20 (0 parada) balancando de leve com um brilho correndo pela tabua."""
import math
from itertools import product

from revisao_06_mecanismos_partes.cores import CONT, MAD, MAD_BRILHO, MAD_L, MAD_S, N
from revisao_06_mecanismos_partes.grade import camada, put, vazio

DICA_TEXTO = {3: (3, 4, 5, 7, 8, 9, 10), 5: (3, 4, 5, 6, 8, 9)}   # duas linhas de "texto"


def dica():
    return [_dica_quadro(q) for q in range(N)]


def _dica_quadro(q):
    g = vazio(16, 20)
    t = 2 * math.pi * q / N
    topo_dx = 0 if q == 0 else int(round(1.2 * math.sin(t)))
    _poste(g, topo_dx)
    tab = _tabua(topo_dx)
    if q > 0:
        _brilho(tab, q, topo_dx)
    camada(g, tab, CONT)
    _pregos(g, topo_dx)
    return g


def _poste(g, topo_dx):
    """Poste: 1 px claro e 1 px escuro, inclina so no alto (fica preso no chao)."""
    for y in range(10, 20):
        dx = topo_dx if y < 13 else 0
        put(g, 7 + dx, y, MAD)
        put(g, 8 + dx, y, CONT)


def _cor_da_tabua(y):
    if y == 1:
        return MAD_L
    if y == 8:
        return MAD_S
    return MAD


def _tabua(dx):
    """Tabua 12x8 (+contorno 14x10), inteira, acompanhando o alto do poste."""
    tab = {(x + dx, y): _cor_da_tabua(y) for y in range(1, 9) for x in range(2, 14)}
    for y, xs in DICA_TEXTO.items():
        for x in xs:
            tab[(x + dx, y)] = CONT
    return tab


def _brilho(tab, q, topo_dx):
    """Brilho que corre pela tabua (diagonal de 2 px)."""
    for k, y in product(range(2), range(2, 8)):
        p = (q + k - (y - 2) // 2 + topo_dx, y)
        if p in tab and tab[p] in (MAD, MAD_L, MAD_S):
            tab[p] = MAD_L if k == 0 else MAD_BRILHO


def _pregos(g, topo_dx):
    for p in [(3, 2), (12, 2)]:
        x = p[0] + topo_dx
        if g[p[1]][x] in (MAD, MAD_L):
            put(g, x, p[1], MAD_S)
