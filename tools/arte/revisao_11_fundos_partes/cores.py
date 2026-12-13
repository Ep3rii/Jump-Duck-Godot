"""Constantes comuns do lote 11: numero de quadros, paleta e a conversao de hex para RGBA."""
import math

from pixelkit.paleta import ENDESGA32

N = 16
TAU = 2 * math.pi
PAL = set(ENDESGA32)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


def hex_de(p):
    return "%02x%02x%02x" % p[:3]
