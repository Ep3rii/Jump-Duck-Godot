"""Moita de taboa balancando e os grupinhos de cogumelos do brejo."""
import math

from revisao_23_brejo_decoracao_partes.cores import (CONT, CREME, FOLHA_CONT, MADEIRA,
                                                     MADEIRA_CLARA, MADEIRA_LUZ, TAU, VERDE,
                                                     VERDE_CLARO, VERDE_ESC)
from revisao_23_brejo_decoracao_partes.grade import G

HASTES_TABOA = [(4, 20, 0, True), (8, 26, 5, True), (11, 17, 10, False), (6, 14, 3, False),
                (13, 12, 8, False)]


def _haste_taboa(g, f, xb, alto, fase, espiga):
    s = math.sin(TAU * (f + fase) / 16.0)
    for k in range(alto):
        dx = int(round(s * (k / alto) ** 2 * 2.2))
        x, y = xb + dx, 27 - k
        g.put(x, y, VERDE if k % 4 else VERDE_ESC)
        if espiga and alto - 8 <= k < alto - 3:
            g.put(x, y, MADEIRA)
            g.put(x + 1, y, MADEIRA_CLARA if k % 2 else MADEIRA_LUZ)
        elif not espiga and k > alto - 4:
            g.put(x, y, VERDE_CLARO)


def taboa(f):
    g = G(16, 28)
    for xb, alto, fase, espiga in HASTES_TABOA:
        _haste_taboa(g, f, xb, alto, fase, espiga)
    g.contorna(FOLHA_CONT, sem_baixo=True)
    return g


def cogumelos(var):
    g = G(16, 10)
    cores = [(MADEIRA_LUZ, MADEIRA_CLARA), (CREME, MADEIRA_CLARA), (VERDE, VERDE_CLARO)][var]
    grupos = [[(4, 4, 3), (10, 6, 2), (13, 7, 1)], [(5, 5, 2), (9, 3, 3)], [(3, 6, 2), (8, 4, 3), (12, 6, 2)]][var]
    for x, topo, r in grupos:
        for y in range(topo + 1, 9):
            g.put(x, y, CREME)
        for dx in range(-r, r + 1):
            g.put(x + dx, topo, cores[0])
        for dx in range(-r + 1, r):
            g.put(x + dx, topo - 1, cores[1] if dx < 0 else cores[0])
    g.contorna(CONT, sem_baixo=True)
    return g
