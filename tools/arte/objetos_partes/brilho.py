"""Brilho de coletar (ainda desenhado na grade de 32)."""
import math

from estilo import Desenho
from objetos_partes.cores import OURO, OURO_L
from pixelkit.paleta import hexc

BRILHO_CENTRO = 16


def brilho(q):
    d = Desenho(32, 32)
    r = int(round(3 + 8 * math.sin(math.pi * q / 15.0)))  # cresce e encolhe em 16 quadros
    c = BRILHO_CENTRO
    d.rect(c - 1, c - r, 2, 2 * r, OURO, "b")
    d.rect(c - r, c - 1, 2 * r, 2, OURO, "b")
    if r >= 7:
        k = r // 2
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.rect(c + sx * k - 1, c + sy * k - 1, 2, 2, OURO_L, "b")
    d.rect(c - 1, c - 1, 2, 2, hexc("ffffff"))
    # sem contorno: a cruz e fina (2 px) e o contorno a deixaria toda escura
    if r > 4:
        for (x, y) in ((c - 1, c - r), (c - 1, c + r - 2), (c - r, c - 1), (c + r - 2, c - 1)):
            d.rect(x, y, 2, 2, OURO_L)
    return d.cv
