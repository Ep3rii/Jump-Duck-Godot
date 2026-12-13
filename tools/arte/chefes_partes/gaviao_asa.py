"""Asa do gaviao chefe: poligono com a borda da frente reta e a de tras em escada (as penas
largas); com dano a escada perde degraus (penas arrancadas)."""
import math
from itertools import product

from chefes_partes.gaviao_cores import G_CONT, G_CONT_DENTRO, G_LUZ

# (u = do ombro para fora, v = para o lado da borda de tras)
G_ASA_FRENTE = [(-3, -4), (6, -5), (14, -4), (20, -2), (23, 0), (24, 2)]
G_ASA_ESCADA = [(22, 4), (19, 4), (19, 7), (15, 7), (15, 10), (10, 10), (10, 12), (4, 12), (-1, 10), (-4, 4)]
LINHAS_ENTRE_PENAS = (10.0, 15.0, 19.0)


def escada(nivel):
    """Borda de tras da asa (penas em escada). Cada estagio de dano arranca penas novas:
    1 = tres dentes (penas faltando) na escada; 2 = a pena do meio inteira (o degrau 10..15
    recua); 4 = a ponta perde um degrau."""
    if nivel <= 0:
        return list(G_ASA_ESCADA)
    if nivel < 4:
        ponta = [(22, 4), (19, 4), (19, 7), (18, 7), (18, 4.5), (16, 4.5), (16, 7)]
    else:
        ponta = [(21, 2), (17, 2), (17, 7)]
    if nivel < 2:
        meio = [(15, 7), (15, 10), (13.5, 10), (13.5, 6.5), (11.5, 6.5), (11.5, 10), (10, 10)]
    else:
        meio = [(15, 7), (10, 7)]
    base = [(10, 12), (7.5, 12), (7.5, 8.5), (5.5, 8.5), (5.5, 12), (4, 12), (-1, 10), (-4, 4)]
    return ponta + meio + base


def asa_pts(sx, sy, ang, k=1.0, nivel=0):
    """Poligono da asa com o ombro em (sx, sy). ang em graus: 90 = para cima, 0 = para tras,
    negativo = para baixo e para tras."""
    a = math.radians(ang)
    D = (-math.cos(a), -math.sin(a))
    N = (D[1], -D[0])
    pts = []
    for u, v in G_ASA_FRENTE + escada(nivel):
        u, v = u * k, v * k
        pts.append((sx + u * D[0] + v * N[0], sy + u * D[1] + v * N[1]))
    return pts, D, N


def asa_detalhe(cv, part, sx, sy, D, N, k, umax=24.0):
    """Linhas entre as penas (marrom escuro) e luz na ponta da asa."""
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.part[y][x] != part or cv.px[y][x] in (G_CONT, G_CONT_DENTRO):
            continue
        rx, ry = x + 0.5 - sx, y + 0.5 - sy
        u = (rx * D[0] + ry * D[1]) / k
        v = (rx * N[0] + ry * N[1]) / k
        if u >= umax - 3.0:
            cv.px[y][x] = G_LUZ
        elif v > 3.0 and any(abs(u - c) < 0.7 for c in LINHAS_ENTRE_PENAS):
            cv.px[y][x] = G_CONT_DENTRO
