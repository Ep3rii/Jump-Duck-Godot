"""Medidas das pecas do mangue e cores (so Endesga 32, conferidas ao importar)."""
from pixelkit.paleta import ENDESGA32

N = 16
LW = 48          # largura das pecas
M0, M1 = 8, 39   # miolo solido (inclusive)
AGUA = 16        # linha d'agua na mangue_base


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in ENDESGA32, h
    return t + (255,)


CONT = c("3e2731")
SOMBRA = c("3e2731")
CASCA = c("733e39")
LUZ = c("b86f50")
MUSGO = c("3e8948")
MUSGO_ESC = c("265c42")
MUSGO_CLARO = c("63c74d")
AF_CONT = c("193c3e")
AF_ESC = c("193c3e")
AF = c("265c42")
AF_LUZ = c("3e8948")
NATA = c("3e8948")

AFOGA = {CONT: AF_CONT, SOMBRA: AF_ESC, CASCA: AF, LUZ: AF_LUZ, MUSGO: AF_LUZ, MUSGO_ESC: AF,
         MUSGO_CLARO: AF_LUZ}
