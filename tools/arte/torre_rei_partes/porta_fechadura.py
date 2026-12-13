"""Fechadura da porta do trono: tranca e medalha (quadros 0-2) e o estouro ao soltar (3-4)."""
import math

from torre_rei_partes.cores import BRANCO, CLAREIA, ESC, OURO, OURO_C
from torre_rei_partes.mascaras import borda_fora, brilho_estrela, pinta, relevo
from torre_rei_partes.porta_batente import PH, PW

MEDALHA = {(x, y) for x in range(PW) for y in range(PH)
           if (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 <= 6.6 ** 2}
TRANCA = {(x, y) for x in range(18, 46) for y in (57, 58)}
FECHADURA = {(30, 54), (31, 54), (32, 54), (33, 54)} - {(30, 54), (33, 54)} | \
    {(x, y) for x in range(30, 34) for y in (55, 56)} | {(x, y) for x in (31, 32) for y in range(57, 61)}


def _gira90(pts):
    return {(89 - y, 26 + x) for x, y in pts}


def pinta_fechadura(qd, f):
    """Quadros 0-2: tranca e medalha; 1 = luz pela fechadura; 2 = a fechadura gira."""
    relevo(qd, TRANCA, OURO)
    pinta(qd, borda_fora(TRANCA), OURO_C)
    relevo(qd, MEDALHA, OURO)
    pinta(qd, borda_fora(MEDALHA), OURO_C)
    # anel interno de relevo
    for x, y in MEDALHA:
        if (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 <= 4.4 ** 2 and \
                (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 > 3.4 ** 2 and x + y > 89:
            qd[y][x] = OURO[2]
    buraco = FECHADURA if f != 2 else _gira90(FECHADURA)
    if f == 2:
        for x, y in MEDALHA:
            qd[y][x] = CLAREIA.get(qd[y][x], qd[y][x])
    pinta(qd, buraco, ESC if f != 1 else OURO[0])
    if f == 1:
        pinta(qd, [(31, 55), (32, 55), (31, 56)], BRANCO)
        brilho_estrela(qd, 27, 53)
    if f == 2:
        brilho_estrela(qd, 37, 52, grande=True)
        brilho_estrela(qd, 26, 63)


def pinta_estouro(qd, f):
    """Quadro 3: a fechadura solta num estouro de brilho; quadro 4: sobra de faiscas."""
    if f == 3:
        _estouro(qd)
    elif f == 4:
        for x, y in ((25, 51), (38, 52), (24, 63), (39, 64), (32, 50)):
            pinta(qd, [(x, y), (x + 1, y)], OURO[0])


def _estouro(qd):
    cx, cy = 32, 58
    for a in range(8):
        ang = a * math.pi / 4
        for r in (4, 5, 6) if a % 2 == 0 else (4, 5):
            x, y = round(cx - 0.5 + r * math.cos(ang)), round(cy - 0.5 + r * math.sin(ang))
            qd[y][x] = BRANCO if r < 6 else OURO[0]
    for x, y in ((31, 57), (32, 57), (31, 58), (32, 58)):
        qd[y][x] = BRANCO
    pinta(qd, [(30, 57), (33, 58), (31, 56), (32, 59)], OURO[0])
