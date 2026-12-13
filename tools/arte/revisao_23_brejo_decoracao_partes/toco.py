"""Toco cortado com aneis e musgo (2 variacoes estaticas)."""
from revisao_23_brejo_decoracao_partes.cores import (CONT, CREME, MADEIRA, MADEIRA_CLARA,
                                                     MADEIRA_ESC, MADEIRA_LUZ, VERDE, VERDE_ESC)
from revisao_23_brejo_decoracao_partes.grade import G

MUSGO_DO_TOCO = ([(6, 6), (7, 6), (6, 7), (5, 8), (6, 8)], [(16, 7), (17, 7), (17, 8), (18, 9), (15, 6)])
GALHINHO_DO_TOCO = ((9, 3, MADEIRA_LUZ), (10, 3, MADEIRA_LUZ), (9, 2, CONT), (10, 2, CONT),
                    (8, 3, CONT), (11, 3, CONT))


def _linha_do_toco(g, y, var):
    e = 5 - (2 if y > 12 else 0) - (1 if y > 14 else 0)
    d = 18 + (2 if y > 12 else 0) + (1 if y > 14 else 0)
    for x in range(e, d + 1):
        cor = MADEIRA_LUZ if x == e else (MADEIRA_ESC if x == d else MADEIRA)
        if (x + y * 2 + var) % 7 == 0 and e < x < d:
            cor = MADEIRA_ESC
        g.put(x, y, cor)


def toco(var):
    g = G(24, 16)
    for y in range(5, 16):
        _linha_do_toco(g, y, var)
    # topo cortado com aneis
    for x in range(6, 18):
        g.put(x, 4, MADEIRA_CLARA)
        g.put(x, 5, CREME if 8 < x < 15 else MADEIRA_CLARA)
    for x in (10, 11, 12, 13):
        g.put(x, 5, MADEIRA_CLARA)
    g.put(11, 5, MADEIRA)
    g.contorna(CONT, sem_baixo=True)
    for x, y in MUSGO_DO_TOCO[0 if var == 0 else 1]:
        g.put(x, y, VERDE if (x + y) % 2 else VERDE_ESC)
    if var == 1:
        for x, y, cor in GALHINHO_DO_TOCO:
            g.put(x, y, cor)
    return g
