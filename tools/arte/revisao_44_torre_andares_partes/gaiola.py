"""Gaiola de ferro pendurada, balancando de leve, com uma pena branca que ficou dentro."""
import math

from revisao_34_torre_decor_partes.cores import (
    BRANCO, CONT_P, CREME, FER, FER_BRILHO, FER_ESC, FER_LUZ, N,
    TAU)
from revisao_34_torre_decor_partes.grade import G

GAIOLA_W, GAIOLA_H = 20, 32
EIXO_X = 10
BALANCO = 2.0          # px que a base anda para cada lado
TETO_Y, PISO_Y = 10, 28
MEIA_LARGURA = 6
BARRAS_DE_TRAS = (-6, 0, 6)
BARRAS_DA_FRENTE = (-3, 3)
# da base para a ponta: (px de barba a esquerda, a direita) da haste
BARBAS_DA_PENA = ((0, 0), (0, 0), (0, 0), (0, 1), (1, 1), (1, 2), (0, 2), (1, 2), (1, 2), (1, 1),
                  (0, 1), (0, 0))
CALAMO = 3             # linhas de baixo, sem barba


class GradeInclinada:
    """Pinta em coordenadas da gaiola (x a partir do eixo), inclinando como um pendulo."""

    def __init__(self, grade, fase):
        self.grade = grade
        self.desvio = BALANCO * math.sin(fase)

    def put(self, x, y, cor):
        self.grade.put(EIXO_X + x + int(round(self.desvio * y / PISO_Y)), y, cor)

    def faixa(self, x0, x1, y, cor):
        for x in range(x0, x1 + 1):
            self.put(x, y, cor)

    def barras(self, posicoes):
        for y in range(TETO_Y + 2, PISO_Y - 1):
            for x in posicoes:
                self.put(x, y, FER_LUZ if x < 0 else FER)


def _corrente_e_argola(inclinada):
    for y in range(4):
        inclinada.put(0, y, FER_LUZ if y % 3 else FER)
    for x, y, cor in ((0, 4, FER_LUZ), (-1, 5, FER_LUZ), (1, 5, FER), (0, 6, FER)):
        inclinada.put(x, y, cor)


def _pena(inclinada, fase):
    """A pena encosta no piso e a ponta de cima atrasa em relacao ao balanco."""
    for i, (esquerda, direita) in enumerate(BARBAS_DA_PENA):
        altura = i / (len(BARBAS_DA_PENA) - 1)
        haste = int(round(-2 + 3.6 * altura ** 1.3 + 1.2 * altura * math.sin(fase - 1.6)))
        y = PISO_Y - 2 - i
        inclinada.faixa(haste - esquerda, haste, y, BRANCO)
        inclinada.faixa(haste + 1, haste + direita, y, FER_BRILHO)
        if i < CALAMO:
            inclinada.put(haste, y, CREME)


def _cupula(inclinada):
    for y in range(7, TETO_Y + 1):
        meia = int(round(MEIA_LARGURA * math.sqrt(1 - ((TETO_Y - y) / 4.0) ** 2)))
        inclinada.faixa(-meia, 1 - meia, y, FER_LUZ)
        inclinada.put(0, y, FER_LUZ)
        inclinada.faixa(meia - 1, meia, y, FER)
    inclinada.faixa(-2, 2, 7, FER_LUZ)
    inclinada.faixa(-MEIA_LARGURA, MEIA_LARGURA, TETO_Y + 1, FER)
    inclinada.put(-5, TETO_Y + 1, FER_BRILHO)


def _piso(inclinada):
    inclinada.faixa(-MEIA_LARGURA, MEIA_LARGURA, PISO_Y - 1, FER_ESC)
    inclinada.faixa(-MEIA_LARGURA - 1, MEIA_LARGURA + 1, PISO_Y, FER_LUZ)
    inclinada.put(-MEIA_LARGURA, PISO_Y, FER_BRILHO)
    inclinada.faixa(-MEIA_LARGURA, MEIA_LARGURA, PISO_Y + 1, FER)


def gaiola(quadro):
    g = G(GAIOLA_W, GAIOLA_H)
    fase = TAU * quadro / N
    inclinada = GradeInclinada(g, fase)
    inclinada.barras(BARRAS_DE_TRAS)
    _pena(inclinada, fase)
    inclinada.barras(BARRAS_DA_FRENTE)
    _piso(inclinada)
    _cupula(inclinada)
    _corrente_e_argola(inclinada)
    # so por fora: entre as barras a parede do andar aparece
    return g.contorna(CONT_P, so_externo=True)
