"""Teia de canto (fios sem contorno) com gota de orvalho correndo e aranha descendo e subindo."""
import math
from itertools import product

from revisao_34_torre_decor_partes.cores import (
    BRANCO, FER_BRILHO, FER_LUZ, FER_PRETO, MAD_ESC, N, TAU, VERM)
from revisao_34_torre_decor_partes.grade import G

RAIOS = [0.0, 0.33, 0.72, 1.12, 1.5, 1.5708]
ANEIS = [6.0, 11.0, 16.5, 22.0, 27.5]


def _ponto(p, r, a):
    """Ponto da teia no raio r e angulo a, balancando com a fase p (mais na ponta)."""
    bal = 0.5 * (r / 28.0) * math.sin(p + r * 0.15)
    return (r * math.cos(a) + bal * 0.4, r * math.sin(a) + bal)


def _arco(g, p, i, r, a0, a1):
    """Trecho do anel i entre dois fios, cedendo no meio."""
    passos = max(2, int(r * (a1 - a0) * 1.6))
    for s in range(passos + 1):
        t = s / float(passos)
        a = a0 + (a1 - a0) * t
        rr = r - 1.1 * math.sin(math.pi * t) * (r / 27.5)
        x, y = _ponto(p, rr, a)
        if x < 31.5 and y < 31.5:
            g.put(x, y, FER_BRILHO if i == len(ANEIS) - 1 else FER_LUZ)


def _fios_e_aneis(g, p):
    for a, k in product(RAIOS, range(0, 31)):     # fios que saem do canto
        x, y = _ponto(p, k, a)
        if x < 31.5 and y < 31.5:
            g.put(x, y, FER_LUZ)
    for i, r in enumerate(ANEIS):
        for j in range(len(RAIOS) - 1):
            _arco(g, p, i, r, RAIOS[j], RAIOS[j + 1])


def _aranha(g, f):
    """Aranha descendo pelo fio e subindo de novo (onda triangular)."""
    ax, ay0 = 21, 12
    desce = (f if f < 8 else 16 - f)
    ay = ay0 + 2 + int(round(desce * 1.9))
    for y in range(ay0, ay):
        g.put(ax, y, FER_BRILHO)
    pernas = f % 2
    for dx, dy in ((-2, -1 + pernas), (2, -1 + pernas), (-2, 1 - pernas), (2, 1 - pernas),
                   (-1, 1), (1, 1)):
        g.put(ax + dx, ay + dy, MAD_ESC)
    g.rect(ax - 1, ay - 1, ax + 1, ay, FER_PRETO)
    g.put(ax, ay + 1, FER_PRETO)
    g.put(ax - 1, ay - 1, VERM)                    # olhinhos
    g.put(ax + 1, ay - 1, VERM)


def teia(f):
    g = G(32, 32)
    p = TAU * f / N
    _fios_e_aneis(g, p)
    # gota de orvalho que corre pelo anel de fora
    t = (f % N) / float(N)
    a = 0.1 + 1.35 * t
    x, y = _ponto(p, ANEIS[3] - 1.1 * math.sin(math.pi * ((a % 0.4) / 0.4)) * 0.8, a)
    g.put(x, y, BRANCO)
    _aranha(g, f)
    return g
