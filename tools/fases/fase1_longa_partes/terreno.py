"""Terreno da fase 1 longa: o comeco copiado da cena atual mais o relevo novo."""
from itertools import product

from fase1_longa_partes.dados import CHEIO, COPIA_ATE, RELEVO, ROWS, SOLTOS, TIRA_COPIA


def monta_terreno(antigo):
    cells = {}
    for (x, y), v in antigo.items():
        if x <= COPIA_ATE and (x, y) not in TIRA_COPIA:
            cells[(x, y)] = v
    for c0, c1, topo in RELEVO:
        for x, y in product(range(c0, c1 + 1), range(topo, ROWS)):
            cells[(x, y)] = CHEIO
    for q in SOLTOS:
        cells[q] = CHEIO
    return cells


def topo_em(cells, x):
    """Linha do primeiro bloco solido da coluna x (de cima para baixo), ou None."""
    ys = [y for (cx, y) in cells if cx == x and (cx, y) not in SOLTOS]
    return min(ys) if ys else None
