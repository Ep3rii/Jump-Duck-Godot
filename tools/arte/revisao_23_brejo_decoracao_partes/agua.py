"""Pecas que boiam: a vitoria-regia com a flor que abre e fecha e as folhinhas girando."""
import math

from revisao_23_brejo_decoracao_partes.cores import (AMARELO, CONT, FOLHA_CONT, MADEIRA,
                                                     MADEIRA_LUZ, ROSA, ROSA_ESC, TAU, VERDE,
                                                     VERDE_CLARO, VERDE_ESC)
from revisao_23_brejo_decoracao_partes.grade import G

LINHA_DAGUA_REGIA = 5
ABERTURA_DA_FLOR = [0, 1, 2, 3, 3, 2, 1, 0]
# 4 posicoes da folhinha girando
FORMAS_DA_FOLHINHA = [[(0, 0), (1, 0), (2, 0), (1, -1)], [(0, -1), (1, 0), (2, 0), (1, -1)],
                      [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (1, -1), (2, 0), (1, 0)]]


def _folha_regia(g, agua, bob):
    """Folha redonda (elipse achatada) com a borda virada, o corte em V e os veios."""
    for x in range(3, 29):
        dx = (x - 16) / 13.0
        if abs(dx) > 1:
            continue
        y = agua - 1 + bob
        g.put(x, y, VERDE)
        g.put(x, y + 1, VERDE_ESC if abs(dx) > 0.85 else VERDE)
        if abs(dx) < 0.9:
            g.put(x, y - 1, VERDE_CLARO if x % 5 else VERDE)
    for x in (16, 17):
        g.put(x, agua - 2 + bob, None)
    for x in (9, 13, 20, 24):
        g.put(x, agua - 1 + bob, VERDE_ESC)


def _flor_regia(g, f, agua, bob):
    abertura = ABERTURA_DA_FLOR[(f // 2) % 8]
    fx, fy = 22, agua - 3 + bob
    g.put(fx, fy, ROSA)
    g.put(fx, fy - 1, ROSA)
    for a in range(1, abertura + 1):
        g.put(fx - a, fy - (1 if a == 1 else 0), ROSA)
        g.put(fx + a, fy - (1 if a == 1 else 0), ROSA_ESC if a > 1 else ROSA)
    if abertura >= 2:
        g.put(fx, fy - 1, AMARELO)
    g.put(fx, fy - 2, CONT)


def vitoria_regia(f):
    g = G(32, 8)
    agua = LINHA_DAGUA_REGIA
    bob = 1 if math.sin(TAU * f / 16.0) > 0.4 else 0
    _folha_regia(g, agua, bob)
    g.contorna(FOLHA_CONT, sem_baixo=False)
    _flor_regia(g, f, agua, bob)
    # marola em volta (na linha d'agua, fora da folha)
    for lado, x0 in ((-1, 2), (1, 29)):
        x = x0 + lado * ((f // 4) % 3)
        if g.get(x, agua + 1) is None:
            g.put(x, agua + 1, VERDE)
    # brilho da nata correndo por baixo da folha (1 px por quadro: cada quadro e um desenho)
    g.put(4 + (f * 3) % 24, 7, VERDE)
    return g


def folhas_agua(f):
    g = G(16, 6)
    for x0, fase, cor in ((3, 0, VERDE), (10, 6, MADEIRA_LUZ)):
        k = (f + fase) % 16
        bob = 1 if math.sin(TAU * k / 16.0) > 0.3 else 0
        giro = k // 4
        for dx, dy in FORMAS_DA_FOLHINHA[giro]:
            g.put(x0 + dx + (k % 2 if giro == 1 else 0), 3 + dy + bob, cor)
        g.put(x0 + 1, 4 + bob, VERDE_ESC if cor == VERDE else MADEIRA)
    g.contorna(FOLHA_CONT)
    # marolinha correndo na linha d'agua (1 px por quadro)
    x = f % 16
    if g.get(x, 5) is None:
        g.put(x, 5, VERDE)
    else:
        g.put((x + 8) % 16, 5, VERDE)
    return g
