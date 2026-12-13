"""Bandeira de saida e checkpoint: mastro verde de 3 px com ponteira dourada."""
import math

from estilo import Desenho
from objetos_partes.cores import (E_CONT, E_OURO, E_OURO_L, E_VERDE, E_VERDE_ESC, E_VERDE_L,
                                  E_VERM, E_VERM_S)
from objetos_partes.desenho_16 import ponto, x2


def _mastro(d, x, y0, y1):
    """Mastro de 3 px: contorno escuro, filete de luz e corpo (luz de cima/esquerda)."""
    for y in range(y0, y1):
        ponto(d, x, y, E_VERDE_ESC)
        ponto(d, x + 1, y, E_VERDE_L)
        ponto(d, x + 2, y, E_VERDE)


def _ponteira(d, x):
    """Bolinha dourada de 5x4 em cima do mastro (x = coluna do contorno esquerdo). Desenhada
    por ultimo, igual em todos os quadros."""
    d.rect(x + 1, 0, 3, 1, E_CONT)
    d.rect(x + 1, 3, 3, 1, E_CONT)
    d.rect(x, 1, 1, 2, E_CONT)
    d.rect(x + 4, 1, 1, 2, E_CONT)
    d.rect(x + 1, 1, 3, 2, E_OURO)
    ponto(d, x + 1, 1, E_OURO_L)


def saida(q):
    d = Desenho(20, 48)
    d.rect(1, 45, 8, 3, E_VERDE, "base")
    d.contorno({"base": E_VERDE_ESC})
    _mastro(d, 3, 4, 45)
    for c in range(14):  # bandeira: colunas de 1 px que sobem e descem numa onda
        h = 11 - c // 4
        dy = int(round(math.sin(q * 2 * math.pi / 16.0 + c * 0.6)))
        y = 5 + (11 - h) // 2 + dy
        d.rect(6 + c, y, 1, h, E_OURO_L if c % 4 != 3 else E_OURO, "bandeira")
    # contorno escuro de 1 px como as outras pecas (caixa, placa, cerca); o laranja #be4a2f
    # nao e escuro e deixava a bandeira sem borda
    d.contorno({"bandeira": E_CONT})
    _ponteira(d, 2)
    return x2(d.cv)


def checkpoint(q):
    """q 0: apagado (bandeira vermelha murcha, presa ao mastro); 1..16: aceso (verde no alto,
    tremulando)."""
    d = Desenho(14, 28)
    d.rect(0, 25, 7, 3, E_VERDE, "base")
    d.contorno({"base": E_VERDE_ESC})
    _mastro(d, 2, 4, 25)
    if q > 0:
        _bandeira_acesa(d, q)
    else:
        _bandeira_apagada(d)
    _ponteira(d, 1)
    return x2(d.cv)


def _bandeira_acesa(d, q):
    for c in range(8):
        h = 7 - c // 2
        dy = int(round(math.sin((q - 1) * 2 * math.pi / 16.0 + c * 0.7)))
        y = 5 + (7 - h) // 2 + dy
        d.rect(5 + c, y, 1, h, E_VERDE_L if c < 6 else E_VERDE, "bandeira")
    d.contorno({"bandeira": E_VERDE_ESC})


def _bandeira_apagada(d):
    for c, (y0, y1) in enumerate(((11, 21), (12, 20), (13, 19), (14, 18), (15, 17))):
        d.rect(5 + c, y0, 1, y1 - y0, E_VERM, "bandeira")
    d.contorno({"bandeira": E_CONT})
    d.rect(5, 18, 1, 2, E_VERM_S)   # dobra do pano, embaixo
    d.rect(6, 17, 1, 2, E_VERM_S)
    ponto(d, 7, 17, E_VERM_S)
