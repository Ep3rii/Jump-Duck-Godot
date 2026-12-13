"""Arvore seca retorcida (48x64) com a barba-de-velho balancando nos galhos."""
import math

from revisao_23_brejo_decoracao_partes.cores import (CONT, FOLHA_CONT, MADEIRA, MADEIRA_ESC,
                                                     MADEIRA_LUZ, TAU, VERDE, VERDE_ESC)
from revisao_23_brejo_decoracao_partes.grade import G

GALHOS = [  # (x0, y0, x1, y1, grossura) a partir do tronco
    (23, 30, 10, 18, 2), (10, 18, 4, 14, 1), (10, 18, 9, 9, 1), (24, 24, 38, 13, 2),
    (38, 13, 45, 10, 1), (38, 13, 36, 5, 1), (24, 18, 21, 4, 2), (21, 4, 17, 1, 1),
    (21, 9, 27, 3, 1), (23, 40, 10, 34, 1),
]
BARBAS = [(6, 15, 7, 0), (11, 19, 9, 5), (33, 15, 8, 3), (43, 11, 10, 9), (36, 7, 6, 12),
          (19, 6, 7, 7), (26, 5, 5, 2)]


def _linha_do_tronco(g, y):
    meio = 24 + int(round(1.5 * math.sin(y * 0.16)))
    larg = 3 + (y - 18) // 14 + (3 if y > 57 else 0) + (2 if y > 61 else 0)
    for x in range(meio - larg // 2, meio + (larg + 1) // 2):
        lado = x - (meio - larg // 2)
        cor = MADEIRA_LUZ if lado == 0 else (MADEIRA_ESC if lado >= larg - 1 else MADEIRA)
        if (x * 3 + y) % 11 == 0 and 0 < lado < larg - 1:
            cor = MADEIRA_ESC
        g.put(x, y, cor)


def _barba(g, f, x0, y0, comp, fase):
    """Um fio de barba-de-velho pendurado, balancando no seu tempo."""
    for k in range(comp):
        s = math.sin(TAU * (f + fase) / 16.0)
        dx = int(round(s * k / max(1, comp - 1) * 1.6))
        cor = VERDE if k % 3 else VERDE_ESC
        g.put(x0 + dx, y0 + k, cor)
        if k < comp - 2 and k % 2 == 0:
            g.put(x0 + dx + 1, y0 + k, VERDE_ESC)
    g.put(x0 + int(round(math.sin(TAU * (f + fase) / 16.0) * 1.6)), y0 + comp, FOLHA_CONT)


def arvore_morta(f):
    g = G(48, 64)
    # tronco retorcido que alarga no pe (raizes)
    for y in range(18, 64):
        _linha_do_tronco(g, y)
    for x0, y0, x1, y1, gr in GALHOS:
        g.linha(x0, y0, x1, y1, MADEIRA, gr)
        g.linha(x0, y0 - 1 if gr > 1 else y0, x1, y1 - (1 if gr > 1 else 0), MADEIRA_LUZ if gr > 1 else MADEIRA)
    g.contorna(CONT, sem_baixo=True)
    # buraco no tronco
    for x, y in ((24, 40), (25, 40), (24, 41), (25, 41), (24, 42)):
        g.put(x, y, MADEIRA_ESC)
    g.put(23, 40, CONT)
    for x0, y0, comp, fase in BARBAS:
        _barba(g, f, x0, y0, comp, fase)
    return g
