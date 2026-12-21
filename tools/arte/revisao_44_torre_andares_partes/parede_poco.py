"""Parede do poco alto (fase 9): seixos arredondados e umidos, com escorridos de limo."""
import math
import random
from itertools import product

from revisao_44_torre_andares_partes.parede_base import (
    LADO, MATIZ_MUSGO, PEDRA, PEDRA_LUZ, REJUNTE, GradeQueEmenda)

COLUNAS, FILEIRAS = 5, 6  # fileiras em numero par: a meia coluna de desvio emenda
JUNTA = 1.5               # folga entre dois seixos vizinhos, em px
RAIO_MAXIMO = 6.6
ESCORRIDOS = ((7, 6, 13), (31, 27, 16), (50, 44, 12), (19, 47, 9), (59, 17, 8))


def _centros(sorteio):
    passo_x, passo_y = LADO / COLUNAS, LADO / FILEIRAS
    return [((i + 0.5 * (j % 2)) * passo_x + sorteio.uniform(-2, 2),
             j * passo_y + sorteio.uniform(-1.2, 1.2))
            for j, i in product(range(FILEIRAS), range(COLUNAS))]


def _ate_o_centro(x, y, centro):
    """(distancia, dx, dy) dando a volta nas bordas; o seixo e mais largo que alto."""
    dx = (x - centro[0] + LADO / 2) % LADO - LADO / 2
    dy = (y - centro[1] + LADO / 2) % LADO - LADO / 2
    return math.hypot(dx * 0.85, dy * 1.1), dx, dy


def _tom_do_seixo(x, y, centros):
    (perto, dx, dy), (segundo, _, _) = sorted(_ate_o_centro(x, y, p) for p in centros)[:2]
    if segundo - perto < JUNTA or perto > RAIO_MAXIMO:
        return REJUNTE
    # brilho de pedra molhada: arco curto no alto a esquerda
    if 3.0 < perto < 4.2 and dy < -1.0 and dx < 2.5:
        return PEDRA_LUZ
    return PEDRA


def _escorrido(g, x, y, comprimento):
    """Limo que desce por cima dos seixos; nas juntas ele some no escuro."""
    for i in range(comprimento):
        largura = 2 if i < comprimento // 2 else 1
        molhados = [px for px in range(x, x + largura) if g.get(px, y + i) != REJUNTE]
        for px in molhados:
            g.put(px, y + i, MATIZ_MUSGO)


def parede_poco():
    g = GradeQueEmenda()
    centros = _centros(random.Random(9))
    for y, x in product(range(LADO), range(LADO)):
        g.put(x, y, _tom_do_seixo(x, y, centros))
    for x, y, comprimento in ESCORRIDOS:
        _escorrido(g, x, y, comprimento)
    return g
