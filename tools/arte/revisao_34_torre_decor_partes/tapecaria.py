"""Tapecaria longa do Rei (gaviao coroado, losangos, franja com borlas) ondulando no vento."""
import math

from revisao_34_torre_decor_partes.cores import (
    CONT, MAD, MAD_LUZ, N, OURO, OURO_ESC, OURO_LUZ, ROXO, TAU, VERM, VERM_ESC)
from revisao_34_torre_decor_partes.grade import G

GAVIAO = ["...o.o.o...", "...ooooo...", "....OOO....", "....OOO....", "#...OOO...#",
          "##..OOO..##", "###OOOOO###", ".#########.", "..#######..", "....###....",
          "...##.##...", "..##...##.."]
ALTO_PANO = 44                                    # pano ate a franja (v 0..43)
CENTROS_BORLAS = (2.5, 8.5, 14.5)


def _franja(g, x, y, u, k):
    """Tres pontas com borla, k linhas abaixo do fim do pano."""
    meio = min(CENTROS_BORLAS, key=lambda cc: abs(u - cc))
    if abs(u + 0.5 - (meio + 0.5)) > 3 - k * 0.75:
        return
    cor = VERM_ESC if k < 3 else OURO
    if k == 0:
        cor = OURO
    g.put(x, y, cor)


def _cor_pano(u, v):
    cor = VERM_ESC
    if u in (1, 16) or v in (1, ALTO_PANO - 2):
        cor = OURO
    elif u in (0, 17) or v in (0, ALTO_PANO - 1):
        cor = ROXO
    elif 22 <= v <= 38 and ((u + v) % 6 == 0 or (u - v) % 6 == 0):
        cor = VERM
    elif v == 20 or v == 40:
        cor = OURO_ESC
    if u == 16 and cor == OURO:
        cor = OURO_ESC
    return cor


def _linha_pano(g, v, y, dx):
    for u in range(18):
        x = 3 + u + dx
        if v >= ALTO_PANO:
            _franja(g, x, y, u, v - ALTO_PANO)
            continue
        g.put(x, y, _cor_pano(u, v))


def _cor_gaviao(ch, i):
    if ch == "O":
        return OURO_ESC if i > 5 else OURO
    return OURO_LUZ if (ch == "o" or i < 5) else OURO


def _linha_gaviao(g, v, y, dx):
    for i, ch in enumerate(GAVIAO[v - 4]):
        if ch != ".":
            g.put(3 + 3 + i + dx, y, _cor_gaviao(ch, i))


def _vara(g):
    """Vara com as pontas de ouro (por cima, presa na parede)."""
    for x in range(1, 23):
        g.put(x, 1, MAD_LUZ)
        g.put(x, 2, MAD)
    for x in (0, 23):
        g.put(x, 1, OURO_LUZ)
        g.put(x, 2, OURO_ESC)
    g.put(1, 0, OURO)
    g.put(22, 0, OURO)
    for x in range(24):
        if g.get(x, 0) is None:
            g.put(x, 0, CONT if x in (0, 2, 21, 23) or 2 <= x <= 21 else None)
        if g.get(x, 3) is None:
            g.put(x, 3, CONT)


def tapecaria(f):
    g = G(24, 56)
    p = TAU * f / N
    for v in range(ALTO_PANO + 6):
        u_ = v / float(ALTO_PANO + 5)
        dx = int(round(2.0 * u_ ** 1.5 * math.sin(p - v * 0.16) + 0.6 * u_ * math.sin(2 * p + v * 0.1)))
        y = 3 + v
        _linha_pano(g, v, y, dx)
        if 4 <= v < 4 + len(GAVIAO):              # gaviao coroado
            _linha_gaviao(g, v, y, dx)
    g.contorna(CONT)
    _vara(g)
    return g
