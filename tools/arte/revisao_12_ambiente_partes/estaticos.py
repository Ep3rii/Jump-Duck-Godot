"""Decalques de quadro unico (linha 8 de decalques_chao.png): pedrinha, entulho, teia e musgo."""
from revisao_12_ambiente_partes.cores import (BRANCO, CINZA, CINZA_E, CINZA_L, CONT, CONT_F,
                                              CONT_P, VERDE, VERDE_E, VERDE_L)
from revisao_12_ambiente_partes.grade import contorno, put, vazio


def pedrinha_chao():
    g = vazio()
    for (x, y) in [(3, 6), (4, 6), (5, 6), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (4, 5)]:
        put(g, x, y, CINZA)
    put(g, 3, 6, CINZA_L)
    put(g, 4, 5, CINZA_L)
    put(g, 2, 7, CINZA_L)
    put(g, 6, 7, CINZA_E)
    put(g, 5, 7, CINZA_E)
    # cabe o contorno embaixo? a pedra encosta no chao: sem contorno embaixo
    contorno(g, CONT, sem_baixo=True)
    return g


def entulho():
    g = vazio()
    for (x, y, cor) in [(2, 6, CINZA_L), (3, 6, CINZA), (2, 7, CINZA), (3, 7, CINZA_E),
                        (5, 7, CINZA), (6, 7, CINZA_E), (5, 6, CINZA_L)]:
        put(g, x, y, cor)
    contorno(g, CONT_P, sem_baixo=True)
    return g


TEIA = [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7),
        (3, 0), (3, 1), (2, 1), (1, 2), (1, 3), (0, 3),
        (6, 0), (6, 1), (5, 2), (5, 3), (3, 5), (2, 5), (1, 6), (0, 6)]


def teia():
    g = vazio()
    for (x, y) in TEIA:
        put(g, x, y, CINZA_L)
    # nos da teia mais claros (onde o fio cruza)
    for (x, y) in [(3, 3), (1, 1), (5, 5)]:
        put(g, x, y, BRANCO)
    return g


def musgo_chao():
    g = vazio()
    for x in range(1, 7):
        put(g, x, 7, VERDE_E if x in (1, 6) else VERDE)
    for x in range(2, 6):
        put(g, x, 6, VERDE)
    put(g, 3, 5, VERDE_L)
    put(g, 2, 6, VERDE_L)
    put(g, 3, 6, VERDE_L)
    contorno(g, CONT_F, sem_baixo=True)
    return g
