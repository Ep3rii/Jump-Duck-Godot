"""Desenho direto nos pixels do jogo (1 px = 1 px no jogo), ampliado 2x para a grade de 32: o
reduz2 ve blocos 2x2 de uma cor so e apenas amostra, entao olho, dentes, focinho branco e pernas
saem exatamente como desenhados (o contorno refeito na reducao comia as pecas de 1-2 px)."""
from itertools import product

from pixelkit.canvas import Canvas


def amplia2(cv):
    """Quadro desenhado em pixels do jogo -> grade de 32 (blocos 2x2 de uma cor so)."""
    out = Canvas(cv.w * 2, cv.h * 2)
    out.blit(cv, 0, 0, 2)
    return out


def mapa(cv, linhas, legenda, ox=0, oy=0):
    """Pinta um mapa de pixels (uma string por linha; '.' = nao mexe)."""
    celulas = ((i, j, ch) for j, ln in enumerate(linhas) for i, ch in enumerate(ln))
    for i, j, ch in celulas:
        if ch != "." and ch in legenda:
            cv.set(ox + i, oy + j, legenda[ch])


def desloca(cv, dx, dy):
    """Copia do quadro com o desenho movido (dx, dy); o que sai da borda some."""
    out = Canvas(cv.w, cv.h)
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c is not None and 0 <= x + dx < cv.w and 0 <= y + dy < cv.h:
            out.px[y + dy][x + dx] = c
    return out


def tira(quadros):
    """Quadros lado a lado numa tira horizontal."""
    w, h = quadros[0].w, quadros[0].h
    cv = Canvas(w * len(quadros), h)
    for i, q in enumerate(quadros):
        cv.blit(q, i * w, 0)
    return cv
