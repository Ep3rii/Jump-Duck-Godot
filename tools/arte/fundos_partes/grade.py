"""Medidas das tiras de fundo e passagem da grade do jogo (16) para a de 32."""
from pixelkit.canvas import Canvas

L = 1024  # largura das tiras
# Colinas desenhadas direto em pixels do jogo (G = 512 de largura) e ampliadas para a grade de 32
G = L // 2


def degrau(v, passo=2):
    return int(round(v / passo)) * passo


def amplia(cv):
    """Peca desenhada direto em pixels do jogo -> grade de 32 (blocos 2x2: o reduz2 so amostra,
    sem refazer contorno)."""
    big = Canvas(cv.w * 2, cv.h * 2)
    big.blit(cv, 0, 0, 2)
    return big


def tira(quadros):
    w, h = quadros[0].w, quadros[0].h
    cv = Canvas(w * len(quadros), h)
    for i, q in enumerate(quadros):
        cv.blit(q, i * w, 0)
    return cv
