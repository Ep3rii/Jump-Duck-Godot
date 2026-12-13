"""Medidas comuns e cores do lote 23 (so Endesga 32, conferidas ao importar)."""
import math

from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA
from pixelkit.paleta import ENDESGA32

N = 16
TAU = 2 * math.pi


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


CONT = c(CONTORNO)
FOLHA_CONT = c(CONTORNO_FOLHA)
MADEIRA_ESC = c("3e2731")
MADEIRA = c("733e39")
MADEIRA_LUZ = c("b86f50")
MADEIRA_CLARA = c("c28569")
VERDE_CLARO = c("63c74d")
VERDE = c("3e8948")
VERDE_ESC = c("265c42")
ROSA = c("f6757a")
ROSA_ESC = c("b55088")
AMARELO = c("fee761")
LARANJA = c("feae34")
CREME = c("ead4aa")
AGUA_ESC = c("3a4466")
AGUA = c("5a6988")
AGUA_LUZ = c("8b9bb4")
