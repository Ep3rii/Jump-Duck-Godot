"""Bolha de folego (ui/bolha_ar.png, quadros de 8x8): linha 0 balancando com reflexo (laco),
linha 1 o estouro em 16 quadros, o ultimo e o anel apagado (estado de bolha gasta)."""
import math

from revisao_10_ui_partes.cores import (AZUL, BOLHA_CONT, BRANCO, CIANO, CINZA_E, N, NOITE_L, TAU)
from revisao_10_ui_partes.grade import borda_de, mascara, put, vazio

FORMA_R = [".####.", "######", "######", "######", "######", ".####."]   # redonda 6x6
FORMA_L = [".#####.", "#######", "#######", "#######", ".#####."]         # achatada 7x5
FORMA_A = [".###.", "#####", "#####", "#####", "#####", "#####", ".###."]  # esticada 5x7
FORMA_G = ["..####..", ".######.", "########", "########", "########", "########",
           ".######.", "..####.."]                                       # inchada 8x8


def forma(linhas, ox, oy):
    return {(x + ox, y + oy) for (x, y) in mascara(linhas)}


def bolha_pinta(pts, glint, extra=None, miolo=AZUL, cima=CIANO, cont=BOLHA_CONT):
    q = vazio(8, 8)
    borda = borda_de(pts)
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    for (x, y) in pts:
        if (x, y) in borda:
            cor = cont
        elif (x - x0) + (y - y0) <= (x1 - x0 + y1 - y0) / 2.0:
            cor = cima                         # metade de cima/esquerda pega a luz
        else:
            cor = miolo
        put(q, x, y, cor)
    for (x, y) in glint:
        if (x, y) in pts and (x, y) not in borda:
            put(q, x, y, BRANCO)
    for (x, y, cor) in (extra or []):
        if (x, y) in pts and (x, y) not in borda:
            put(q, x, y, cor)
    return q


def bolha_oscilar(f):
    """Balanca 1 px para os lados e para cima/baixo, respira (achata/estica) e o reflexo anda."""
    t = f / N
    dx = round(math.sin(TAU * t))
    dy = round(0.9 * math.sin(TAU * t * 2 + 0.5))
    c2 = math.cos(TAU * t * 2)
    if c2 > 0.75:
        linhas, ox, oy = FORMA_L, 0, 2
    elif c2 < -0.75:
        linhas, ox, oy = FORMA_A, 2, 0
    else:
        linhas, ox, oy = FORMA_R, 1, 1
    ox = max(0, min(8 - len(linhas[0]), ox + dx))
    oy = max(0, min(8 - len(linhas), oy + dy))
    pts = forma(linhas, ox, oy)
    g = [[(1, 1)], [(1, 1), (2, 1)], [(2, 1)], [(1, 1), (1, 2)]][f % 4]
    glint = [(ox + x, oy + y) for (x, y) in g]
    w, h = len(linhas[0]), len(linhas)
    rebate = [(w - 2, h - 2), (w - 3, h - 2), (w - 2, h - 3), (w - 3, h - 3)][(f // 4) % 4]
    extra = [(ox + rebate[0], oy + rebate[1], CIANO)]
    return bolha_pinta(pts, glint, extra)


def anel_vazio_pts():
    pts = forma(FORMA_R, 1, 1)
    return sorted(borda_de(pts), key=lambda p: math.atan2(p[1] - 3.5, p[0] - 3.5))


def _bolha_inchada():
    q = vazio(8, 8)
    pts = forma(FORMA_G, 0, 0)
    for (x, y) in borda_de(pts):
        put(q, x, y, BRANCO)
    for (x, y) in pts - borda_de(pts):
        put(q, x, y, CIANO if (x + y) % 2 else BRANCO)
    return q


def _gotas(q, k):
    """Gotinhas voando para fora e caindo (k = 0..11 depois da bolha inchada)."""
    n_gotas = 8 if k < 4 else (6 if k < 7 else (4 if k < 10 else 2))
    raio = 2.3 + k * 0.32
    queda = 0.035 * k * k
    for g in range(n_gotas):
        a = TAU * g / 8 + 0.35 + k * 0.05
        x = 3.5 + math.cos(a) * raio
        y = 3.5 + math.sin(a) * raio * 0.9 + queda
        xi, yi = int(math.floor(x + 0.5)), int(math.floor(y + 0.5))
        cor = BRANCO if k < 2 else (CIANO if k < 6 else (AZUL if k < 9 else BOLHA_CONT))
        put(q, xi, yi, cor)
        if k < 3:
            # rastro curto atras da gota
            put(q, int(math.floor(3.5 + math.cos(a) * (raio - 1.2) + 0.5)),
                int(math.floor(3.5 + math.sin(a) * (raio - 1.2) * 0.9 + 0.5)), CIANO)


def bolha_estouro(f):
    if f == 0:
        return bolha_pinta(forma(FORMA_R, 1, 1), [(2, 2), (3, 2), (2, 3)], miolo=CIANO)
    if f == 1:
        return bolha_pinta(forma(FORMA_L, 0, 2), [(1, 3), (2, 3), (3, 3)], miolo=CIANO)
    if f == 2:
        return _bolha_inchada()
    # o anel apagado vai aparecendo por baixo das gotas
    q = vazio(8, 8)
    anel = anel_vazio_pts()
    if f >= 8:
        mostra = int(round(len(anel) * (f - 7) / 8.0))
        for i, (x, y) in enumerate(anel[:mostra]):
            put(q, x, y, CINZA_E if f >= 12 or i % 2 == 0 else NOITE_L)
    if f == 15:
        return q
    _gotas(q, f - 3)
    return q


def bolhas():
    return [bolha_oscilar(f) for f in range(N)], [bolha_estouro(f) for f in range(N)]
