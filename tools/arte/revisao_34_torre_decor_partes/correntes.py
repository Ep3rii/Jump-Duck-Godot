"""Correntes que balancam como pendulo (gancho e argola) e o trecho reto que repete."""
import math

from revisao_34_torre_decor_partes.cores import (
    CONT_P, FER, FER_BRILHO, FER_ESC, FER_LUZ, N, TAU)
from revisao_34_torre_decor_partes.grade import G

COR_X = (7, 17)       # onde cada corrente fica presa (x do quadro)
COR_COMP = (40, 28)   # comprimento ate o gancho / a argola


def _elo(s):
    """Desenho da corrente na posicao s (ao longo dela): 'O' = elo de frente (aberto no meio),
    '|' = elo de lado. Periodo de 8 px."""
    q = s % 8
    if q < 4:
        return "O", q
    return "|", q - 4


def _pinta_elo(g, x, y, s):
    tipo, q = _elo(s)
    if tipo != "O":
        g.put(x, y, FER if q in (1, 2) else FER_ESC)
        return
    if q in (0, 3):
        g.put(x, y, FER_LUZ)
        return
    g.put(x - 1, y, FER_LUZ)
    g.put(x + 1, y, FER_ESC)


def _gancho(g, x, y):
    g.put(x, y + 1, FER_LUZ)
    g.put(x, y + 2, FER_LUZ)
    g.put(x, y + 3, FER)
    g.put(x + 1, y + 4, FER)
    g.put(x + 2, y + 3, FER_ESC)
    g.put(x + 2, y + 2, FER_BRILHO)


def _argola(g, x, y):
    for a in range(12):
        t = TAU * a / 12
        g.put(x + 2.2 * math.sin(t), y + 3 - 2.2 * math.cos(t), FER_LUZ if math.sin(t) < 0.3 else FER_ESC)


def _corrente(g, x0, comp, ang, ponta):
    sx, sy = math.sin(ang), math.cos(ang)
    fim = (x0, 0)
    for s in range(comp):
        x, y = x0 + s * sx, s * sy
        _pinta_elo(g, x, y, s)
        fim = (x, y)
    if ponta == "gancho":
        _gancho(g, *fim)
    else:
        _argola(g, *fim)


def correntes(f):
    g = G(24, 48)
    p = TAU * f / N
    _corrente(g, COR_X[0], COR_COMP[0], 0.08 * math.sin(p), "gancho")
    _corrente(g, COR_X[1], COR_COMP[1], 0.095 * math.sin(p + 1.9), "argola")
    return g.contorna(CONT_P)


def corrente_elo():
    g = G(24, 16)
    for x0 in COR_X:
        for s in range(16):
            _pinta_elo(g, x0, s, s)
    # o contorno do trecho reto emenda com o vizinho em cima e embaixo: so dos lados
    viz = [(x, y) for y in range(16) for x in range(24) if g.get(x, y) is not None]
    for x, y, dx in ((x, y, dx) for x, y in viz for dx in (-1, 1)):
        if g.get(x + dx, y) is None:
            g.put(x + dx, y, CONT_P)
    return g
