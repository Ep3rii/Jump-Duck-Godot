"""Celulas solidas do Caminho a partir da tabela de relevo."""
from itertools import product

from caminho_longo_partes.relevo import CHAO, LAJES, ROWS, linha

BLOCO = (0, 1, 3, 0)  # bloco cheio de grama (o auto-tile de level.gd escolhe o desenho)


def monta_terreno():
    celulas = {}
    for c0, c1, altura in CHAO:
        for x, y in product(range(c0, c1 + 1), range(linha(altura), ROWS)):
            celulas[(x, y)] = BLOCO
    for c0, c1, altura in LAJES:
        for x in range(c0, c1 + 1):
            celulas[(x, linha(altura))] = BLOCO
    return celulas
