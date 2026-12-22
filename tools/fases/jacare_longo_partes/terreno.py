"""Celulas solidas do Jacare Gigante a partir da tabela de relevo: lama, pedra e a parede do covil."""
from itertools import product

from jacare_longo_partes.relevo import (BASE, CAVERNA, CHAO, PAREDOES, PEDRAS, PRATELEIRAS, ROWS,
                                        VAO_DA_CAVERNA, linha)

BLOCO = (0, 1, 3, 0)  # bloco cheio (o auto-tile de level.gd escolhe o desenho)


def _celulas(retangulos):
    """retangulos: (coluna inicial, coluna final, linha inicial, linha final + 1)."""
    return {celula: BLOCO for c0, c1, l0, l1 in retangulos for celula in product(range(c0, c1 + 1), range(l0, l1))}


def monta_pedras():
    return _celulas((c0, c1, linha(topo), min(ROWS, linha(base))) for c0, c1, topo, base in PEDRAS)


def monta_paredoes():
    """A parede do poco do covil: camada propria, na frente da agua."""
    return _celulas((c0, c1, 0, BASE + afundados) for c0, c1, afundados in PAREDOES)


def monta_fundo_do_covil():
    """A lama atras da caverna: sem ela o ceu apareceria la dentro."""
    return _celulas([(CAVERNA[0], CAVERNA[1], linha(VAO_DA_CAVERNA), ROWS)])


def monta_terreno():
    lama = _celulas((c0, c1, linha(altura), ROWS) for c0, c1, altura in CHAO)
    lama |= _celulas([(CAVERNA[0], CAVERNA[1], 0, linha(VAO_DA_CAVERNA))])
    lama |= _celulas((c0, c1, linha(altura), linha(altura) + 1) for c0, c1, altura in PRATELEIRAS)
    return {celula: bloco for celula, bloco in lama.items() if celula not in monta_pedras()}
