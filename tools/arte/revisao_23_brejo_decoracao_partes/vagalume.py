"""Vaga-lume 8x8 batendo as asas com a luz do rabo pulsando."""
from revisao_23_brejo_decoracao_partes.cores import (AGUA_LUZ, AMARELO, LARANJA, MADEIRA,
                                                     MADEIRA_ESC, MADEIRA_LUZ)
from revisao_23_brejo_decoracao_partes.grade import G

LUZ_POR_QUADRO = [0, 4, 1, 2, 3, 3, 3, 3, 2, 1, 4, 0, 4, 0, 5, 5]
COR_DO_RABO = {0: MADEIRA_ESC, 4: MADEIRA, 5: MADEIRA_LUZ, 1: LARANJA, 2: AMARELO, 3: AMARELO}
POSICOES_DA_ASA = [[(3, 3), (2, 3)], [(3, 2), (2, 2)], [(3, 2), (4, 2)], [(2, 4), (3, 3)]]


def vagalume(f):
    """Vaga-lume batendo as asas (4 posicoes) com a luz do rabo pulsando: apagada (3e2731),
    morna (733e39/b86f50), acesa (feae34) e no pico (fee761 com a aureola feae34)."""
    g = G(8, 8)
    luz = LUZ_POR_QUADRO[f]
    g.put(3, 4, MADEIRA_ESC)
    g.put(4, 4, COR_DO_RABO[luz])
    for x, y in POSICOES_DA_ASA[f % 4]:
        g.put(x, y, AGUA_LUZ)
    if luz >= 2 and luz <= 3:
        g.put(5, 4, LARANJA)
    if luz == 3:
        g.put(4, 5, LARANJA)
        g.put(4, 3, LARANJA)
    return g
