"""Estante de livros (2 arrumacoes sorteadas com semente fixa por variante)."""
import random

from revisao_34_torre_decor_partes.cores import (
    AZUL, AZUL_ESC, AZUL_LUZ, BRANCO, CONT, CREME, FER_PRETO, MAD, MAD_CLARA, MAD_ESC, MAD_LUZ,
    MAD_MEIO, OURO, OURO_ESC, OURO_SOMBRA, ROXO, ROXO_LUZ, VERDE, VERDE_ESC, VERDE_LUZ, VERM,
    VERM_ESC, VERM_LUZ)
from revisao_34_torre_decor_partes.grade import G

LIVROS = [(VERM_LUZ, VERM, VERM_ESC), (AZUL, AZUL_ESC, FER_PRETO), (VERDE_LUZ, VERDE, VERDE_ESC),
          (OURO, OURO_ESC, OURO_SOMBRA), (ROXO_LUZ, ROXO, MAD_ESC), (CREME, MAD_CLARA, MAD_MEIO),
          (MAD_MEIO, MAD_LUZ, MAD)]


def _livros_deitados(g, rnd, x, y1):
    w = rnd.choice((5, 6))
    y = y1
    for _ in range(rnd.choice((2, 3))):
        cl, cb, ce = rnd.choice(LIVROS)
        g.rect(x, y - 1, x + w - 1, y, cb)
        g.rect(x, y - 1, x + w - 1, y - 1, cl)
        g.put(x + w - 1, y, ce)
        g.put(x, y, CREME)  # paginas na ponta
        y -= 2
    return x + w


def _frasco(g, rnd, x, y1):
    cor = rnd.choice((AZUL, VERDE_LUZ, VERM))
    g.rect(x, y1 - 3, x + 2, y1, cor)
    g.put(x, y1 - 3, AZUL_LUZ if cor == AZUL else BRANCO)
    g.put(x + 2, y1 - 1, FER_PRETO)
    g.put(x + 1, y1 - 4, MAD_MEIO)        # rolha
    g.put(x + 1, y1 - 5, MAD)
    return x + 3


def _livro_em_pe(g, rnd, x, y0, y1, sorte, sobra):
    w = 3 if (sorte > 0.8 and sobra >= 3) else min(2, sobra)
    alto = rnd.randint(max(4, (y1 - y0 + 1) - 3), y1 - y0 + 1)
    cl, cb, ce = rnd.choice(LIVROS)
    topo = y1 - alto + 1
    for i in range(w):
        cor = (cl, cb, ce)[0 if i == 0 else (2 if i == w - 1 and w == 3 else 1)]
        for y in range(topo, y1 + 1):
            g.put(x + i, y, cor)
    if rnd.random() < 0.5:                   # faixa do titulo
        for i in range(w):
            g.put(x + i, topo + 2, OURO if cb != OURO_ESC else CREME)
    if rnd.random() < 0.3:
        for i in range(w):
            g.put(x + i, y1 - 1, ce)
    return x + w


def _prateleira(g, rnd, y0, y1):
    x = 4
    while x <= 27:
        sorte = rnd.random()
        sobra = 27 - x + 1
        if sorte < 0.07 and sobra >= 2:          # vao
            x += rnd.choice((1, 2))
        elif sorte < 0.17 and sobra >= 7:
            x = _livros_deitados(g, rnd, x, y1)
        elif sorte < 0.23 and sobra >= 3:
            x = _frasco(g, rnd, x, y1)
        else:
            x = _livro_em_pe(g, rnd, x, y0, y1, sorte, sobra)


def _armario(g):
    """Armario de baixo: duas portas com almofada e puxadores."""
    g.rect(4, 38, 27, 43, MAD)
    for xa, xb in ((5, 14), (17, 26)):
        g.rect(xa, 38, xb, 38, MAD_LUZ)
        g.rect(xa + 1, 39, xb - 1, 42, MAD_ESC)
        g.rect(xa + 2, 40, xb - 2, 41, MAD)
        g.put(xa + 1, 39, MAD)
    g.put(15, 40, OURO)
    g.put(16, 40, OURO)


def estante(var):
    g = G(32, 48)
    rnd = random.Random(3400 + var * 77)
    g.rect(4, 4, 27, 43, MAD_ESC)                 # fundo da estante (sombra)
    g.rect(1, 1, 30, 1, MAD_LUZ)                  # cornija
    g.rect(1, 2, 30, 2, MAD)
    g.rect(2, 3, 29, 3, MAD_ESC)
    g.put(1, 2, MAD_LUZ)
    for y in range(3, 44):                        # montantes
        g.put(2, y, MAD_LUZ)
        g.put(3, y, MAD)
        g.put(28, y, MAD_LUZ)
        g.put(29, y, MAD)
    for y0, y1 in ((4, 13), (16, 24), (27, 35)):
        _prateleira(g, rnd, y0, y1)
    for y in (14, 25, 36):                        # tabuas das prateleiras
        g.rect(4, y, 27, y, MAD_LUZ)
        g.rect(4, y + 1, 27, y + 1, MAD)
        g.put(4, y + 1, MAD_ESC)
    _armario(g)
    g.rect(1, 44, 30, 44, MAD_LUZ)                # rodape
    g.rect(1, 45, 30, 46, MAD)
    g.rect(2, 46, 29, 46, MAD_ESC)
    return g.contorna(CONT)
