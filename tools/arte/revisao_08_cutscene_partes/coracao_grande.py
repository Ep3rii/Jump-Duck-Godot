"""Coracao grande do encontro (32x32, 16 tamanhos).

16 tamanhos unicos (largura x altura) do coracao do encontro; o jogo cresce de 0 a 15 e depois
bate alternando 15/13. Miolo e43b44, sombra a22633 embaixo/direita, luz f6757a e brilho branco
no lobo esquerdo, contorno 3e2731."""
from itertools import product

from revisao_08_cutscene_partes.cores import BRANCO, CONT, VERM, VERM_E, VERM_L
from revisao_08_cutscene_partes.grade import pinta, vazio

CORACAO_TAM = [(8, 7), (10, 9), (11, 10), (12, 11), (14, 12), (15, 13), (16, 15), (18, 16),
               (19, 17), (20, 18), (22, 20), (23, 21), (24, 22), (26, 23), (27, 25), (28, 26)]


def _dentro_coracao(u, v):
    # (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0, com y para cima
    a = u * u + v * v - 1
    return a * a * a - u * u * v * v * v <= 0


def _brilho(cores, cel, b):
    if b in cel:
        cores[b] = BRANCO


def _quadro(w, h):
    g = vazio(32, 32)
    cx, cy = 16.0, 16.0
    cel = {(x, y) for y, x in product(range(32), range(32))
           if _dentro_coracao((x + 0.5 - cx) / (w / 2.0) * 1.14,
                              -((y + 0.5 - cy) / (h / 2.0) * 1.12 - 0.12))}
    cores = {}
    for (x, y) in cel:
        cores[(x, y)] = VERM
        if (x + 1, y) not in cel or (x, y + 1) not in cel or (x + 1, y + 1) not in cel:
            cores[(x, y)] = VERM_E  # sombra na beirada de baixo/direita
    lx, ly = cx - w * 0.24, cy - h * 0.18  # luz no lobo esquerdo
    rx, ry = max(1.0, w * 0.10), max(0.8, h * 0.08)
    for (x, y) in cel:
        if ((x + 0.5 - lx) / rx) ** 2 + ((y + 0.5 - ly) / ry) ** 2 <= 1.0 and cores[(x, y)] == VERM:
            cores[(x, y)] = VERM_L
    if w >= 14:  # brilho branco de 1 px no alto da luz
        _brilho(cores, cel, (int(lx - rx * 0.4), int(ly - ry * 0.3)))
    if w >= 22:
        _brilho(cores, cel, (int(lx + rx * 0.9), int(ly - ry)))
    pinta(g, cores, CONT)
    return g


def coracao_grande():
    return [_quadro(w, h) for w, h in CORACAO_TAM]
