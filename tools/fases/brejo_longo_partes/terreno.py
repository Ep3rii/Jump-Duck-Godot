"""Celulas solidas do Brejo a partir da tabela de relevo."""
from itertools import product

from brejo_longo_partes.relevo import (BASE, CAVERNA, CHAO, LAJES, PAREDOES, ROWS, VAO_DA_CAVERNA, linha)

BLOCO = (0, 1, 3, 0)  # bloco cheio (o auto-tile de level.gd escolhe o desenho)


def _retangulos():
    """(coluna inicial, coluna final, linha inicial, linha final + 1) de tudo que e lama."""
    for c0, c1, altura in CHAO:
        yield c0, c1, linha(altura), ROWS
    for c0, c1, altura in LAJES:
        yield c0, c1, linha(altura), linha(altura) + 1
    yield CAVERNA[0], CAVERNA[1], 0, linha(VAO_DA_CAVERNA)


def _celulas(retangulos):
    return {celula: BLOCO for c0, c1, l0, l1 in retangulos
            for celula in product(range(c0, c1 + 1), range(l0, l1))}


def monta_terreno():
    return _celulas(_retangulos())


def monta_paredoes():
    """Paredes da caverna, do alto da sala ate dentro d'agua: camada propria, na frente da agua. (Se
    comecassem no teto da caverna, o ambiente plantaria tufos no topo delas, no meio da lama.)"""
    return _celulas((c0, c1, 0, BASE + afundados) for c0, c1, afundados in PAREDOES)
