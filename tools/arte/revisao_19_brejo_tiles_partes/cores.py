"""Cores do lote 19: so Endesga 32 (alfa 0/255) e os grupos de cor do tileset de grama."""
from pixelkit.paleta import ENDESGA32

PAL = set(ENDESGA32)
GRAMA = {"63c74d", "3e8948", "265c42", "193c3e"}
FLOR = {"ffffff", "feae34", "fee761", "d77643"}


def hx(c):
    return "%02x%02x%02x" % tuple(c[:3])


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


def ruido_da_posicao(*v):
    """Numero 0..999 fixo para a posicao: as manchas e fiapos saem sempre iguais."""
    n = 0
    for i, x in enumerate(v):
        n ^= (x + 17) * (73856093, 19349663, 83492791, 2654435761)[i % 4]
    return abs(n) % 1000
