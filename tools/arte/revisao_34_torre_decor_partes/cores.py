"""Cores da Endesga 32 usadas na decoracao da torre e as medidas comuns do laco animado."""
import math

from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA
from pixelkit.paleta import ENDESGA32

N = 16
TAU = 2 * math.pi
PAL = set(ENDESGA32)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


CONT = c(CONTORNO)          # madeira, pano, objetos
CONT_P = c(CONTORNO_PEDRA)  # ferro e pedra da torre
# madeira
MAD_CLARA, MAD_LUZ, MAD, MAD_ESC = c("e4a672"), c("b86f50"), c("733e39"), c("3e2731")
MAD_MEIO = c("c28569")
# ferro
FER_BRILHO, FER_LUZ, FER, FER_ESC, FER_PRETO = c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466"), c("262b44")
NOITE = c("181425")
BRANCO = c("ffffff")
# pano e ouro
VERM_LUZ, VERM, VERM_ESC = c("f6757a"), c("e43b44"), c("a22633")
ROXO, ROXO_LUZ = c("68386c"), c("b55088")
OURO_LUZ, OURO, OURO_ESC, OURO_SOMBRA = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
CREME, PELE = c("ead4aa"), c("e8b796")
AZUL_ESC, AZUL, AZUL_LUZ = c("124e89"), c("0099db"), c("2ce8f5")
VERDE_ESC, VERDE, VERDE_LUZ = c("265c42"), c("3e8948"), c("63c74d")
