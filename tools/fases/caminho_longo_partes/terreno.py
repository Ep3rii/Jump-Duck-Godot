"""Celulas do Caminho a partir da tabela de relevo: as solidas e a parede do fundo da toca."""
from itertools import product

from caminho_longo_partes.relevo import CHAO, DIVISORIA, FRESTAS, LAJES, MORRO, NICHO, ROWS, altura_em, linha

BLOCO = (0, 1, 3, 0)  # bloco cheio de grama (o auto-tile de level.gd escolhe o desenho)


def _retangulo(c0, c1, de_baixo, de_cima):
    return {(x, linha(altura)) for x, altura in product(range(c0, c1 + 1), range(de_baixo, de_cima + 1))}


def monta_terreno():
    celulas = {}
    for c0, c1, altura in CHAO:
        for x, y in product(range(c0, c1 + 1), range(linha(altura), ROWS)):
            celulas[(x, y)] = BLOCO
    for c0, c1, altura in LAJES:
        for x in range(c0, c1 + 1):
            celulas[(x, linha(altura))] = BLOCO
    abertas = {coluna for coluna, _ in FRESTAS}
    teto = {(x, y) for x, y in _retangulo(*MORRO) if x not in abertas}
    celulas.update(dict.fromkeys(teto | _retangulo(*DIVISORIA), BLOCO))
    for celula in _retangulo(*NICHO):
        del celulas[celula]
    return celulas


def monta_fundo_da_toca():
    """Terra atras dos corredores e do nicho; no buraco do chao ela falta, como nos outros buracos."""
    c0, c1, teto, _ = MORRO
    corredores = {(x, y) for x, y in _retangulo(c0, c1, 1, teto - 1) if altura_em(x) is not None or y < linha(1)}
    return dict.fromkeys(corredores | _retangulo(*NICHO), BLOCO)
