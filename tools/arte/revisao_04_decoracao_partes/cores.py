"""Cores do lote 4 (RGBA da Endesga 32): contornos por familia e os 3 tons da folhagem."""
from fazenda_partes import cores as fz_cores
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = fz_cores.PAL
C_BICHO, C_FOLHA, C_PEDRA = c(CONTORNO), c(CONTORNO_FOLHA), c(CONTORNO_PEDRA)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
LUZ, MEIO, SOMBRA = c("63c74d"), c("3e8948"), c("265c42")
