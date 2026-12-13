"""Brilho de coletar (16 quadros, sem laco: ponto, cruz, anel, faiscas caindo) e a estrelinha
de item de 8x8. Sem contorno (efeito)."""
import math
from itertools import product

from revisao_03_itens_partes.cores import AMAR, AMAR_S, BRANCO, LARANJA
from revisao_03_itens_partes.quadros import cruz
from torre_rei_partes.mascaras import V4, vazio

DIRS8 = [(math.cos(2 * math.pi * k / 8 - math.pi / 2), math.sin(2 * math.pi * k / 8 - math.pi / 2))
         for k in range(8)]
X, Y = 8, 8


def _anel(qd, cx, cy, r, cor, passo=1):
    pts = []
    for y, x in product(range(16), range(16)):
        d = math.hypot(x - cx, y - cy)
        if abs(d - r) < 0.5:
            pts.append((x, y))
    pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    for i, (x, y) in enumerate(pts):
        if i % passo == 0:
            qd[y][x] = cor


def _faiscas(qd, r, cai, cor, cauda=None, quais=range(8)):
    for k in quais:
        dx, dy = DIRS8[k]
        x, y = 8 + int(round(dx * r)), 8 + int(round(dy * r)) + cai
        if 0 <= x < 16 and 0 <= y < 16:
            qd[y][x] = cor
        if cauda is None:
            continue
        tx, ty = 8 + int(round(dx * (r - 1))), 8 + int(round(dy * (r - 1))) + max(0, cai - 1)
        if 0 <= tx < 16 and 0 <= ty < 16 and qd[ty][tx] is None:
            qd[ty][tx] = cauda


def brilho():
    return _brilho_abrindo() + _brilho_anel_e_faiscas()


def _brilho_abrindo():
    """Quadros 0-5: o ponto abre em cruz."""
    qs = []
    q = vazio(16, 16); q[Y][X] = BRANCO; qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 1, BRANCO, AMAR); qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 2, BRANCO, AMAR); cruz(q, X, Y, 1, BRANCO, BRANCO); qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 3, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        q[Y + dy][X + dx] = AMAR
    qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 5, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 2, BRANCO, BRANCO)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        q[Y + dy][X + dx] = BRANCO
    qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 6, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO)
    for dx, dy in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
        q[Y + dy][X + dx] = AMAR
    qs.append(q)
    return qs


def _brilho_anel_e_faiscas():
    """Quadros 6-15: vira anel e solta faiscas que caem e somem."""
    qs = []
    q = vazio(16, 16); _anel(q, X, Y, 3, AMAR); cruz(q, X, Y, 6, BRANCO, AMAR_S); q[Y][X] = AMAR
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 4, AMAR)
    for dx, dy in V4:
        q[Y + dy * 4][X + dx * 4] = BRANCO
    cruz(q, X, Y, 1, BRANCO, AMAR_S)
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 5, AMAR); q[Y][X] = AMAR_S
    for dx, dy in V4:
        q[Y + dy * 5][X + dx * 5] = BRANCO
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 6, AMAR_S, passo=2); _faiscas(q, 6, 0, BRANCO, AMAR)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 0, AMAR, AMAR_S); q[Y][X] = AMAR_S
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 1, AMAR, AMAR_S)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 2, AMAR_S, None)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 3, AMAR_S, None, quais=(1, 3, 5, 6, 7))
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 4, AMAR_S, None, quais=(2, 5, 7))
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 5, LARANJA, None, quais=(3, 6))
    qs.append(q)
    return qs


def brilho_mini():
    """Estrelinha de item 8x8 (centro em 4,4): acende, abre em cruz, gira para xis, volta a
    cruz, fecha e some. Os 16 quadros sao todos diferentes (o ultimo e vazio)."""
    qs = []
    X = Y = 4

    def q8():
        return vazio(8, 8)

    def xis(qd, b, miolo, cor, ponta=None):
        qd[Y][X] = miolo
        for i in range(1, b + 1):
            cc = ponta if (ponta is not None and i == b and b > 1) else cor
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                qd[Y + dy * i][X + dx * i] = cc
    q = q8(); q[Y][X] = AMAR_S; qs.append(q)
    q = q8(); q[Y][X] = AMAR; qs.append(q)
    q = q8(); q[Y][X] = BRANCO; qs.append(q)
    q = q8(); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 1, BRANCO, AMAR); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 3, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR); xis(q, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); xis(q, 2, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); xis(q, 2, BRANCO, AMAR, AMAR_S); qs.append(q)
    q = q8(); xis(q, 1, BRANCO, AMAR); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR_S, LARANJA); qs.append(q)
    q = q8(); cruz(q, X, Y, 1, AMAR, AMAR_S); qs.append(q)
    q = q8(); xis(q, 1, AMAR, AMAR_S); qs.append(q)
    q = q8(); q[Y][X] = AMAR_S; q[Y - 1][X] = LARANJA; qs.append(q)
    qs.append(q8())
    return qs
