"""Cores do lote 17 (so Endesga 32) e a conversao de hex para RGBA com a conferencia da paleta."""
from pixelkit.paleta import ENDESGA32

N = 16  # quadros de cada icone animado
PAL = set(ENDESGA32)

BRANCO, CINZA_L, CINZA, CINZA_E, NOITE_L, NOITE, PRETO = (
    "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44", "181425")
AMAR_L, AMAR, LARANJA = "fee761", "feae34", "f77622"
MAD_BRILHO, MAD_LUZ, MAD, MAD_E, MAD_N = "e4a672", "d77643", "b86f50", "733e39", "3e2731"
SOMBRA = PRETO


def rgba(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)
