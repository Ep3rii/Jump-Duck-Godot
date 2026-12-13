"""Ajudas do desenho direto em pixels do jogo (16 px por bloco)."""
from pixelkit.canvas import Canvas


def x2(cv):
    """Desenho em pixels do jogo -> grade de 32 (cada pixel vira um bloco 2x2)."""
    big = Canvas(cv.w * 2, cv.h * 2)
    big.blit(cv, 0, 0, 2)
    return big


def ponto(d, x, y, cor, parte=None):
    d.cv.set(x, y, cor, parte)
