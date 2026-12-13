"""Botoes de toque (ui/botoes_toque.png, 240x80): em cima (48x48) o direcional solto e os 4 bracos
apertados; embaixo (32x32) A solto/apertado, B solto/apertado e pausa solta/apertada."""
import math
from itertools import product

from PIL import Image

from revisao_10_ui_partes.cores import (AMAR, AMAR_L, BRANCO, CINZA, CINZA_E, CINZA_L, LARANJA,
                                         MAD_CLARA, MARROM, MARROM_E, MOLDURA, NOITE, NOITE_L)
from revisao_10_ui_partes.grade import borda_de, pinta, put, vazio
from revisao_10_ui_partes.imagens import tira
from revisao_10_ui_partes.kit_ui import rr

DPAD_C = (24, 24)
DPAD_B, DPAD_L = 13, 9
DIRS = {"cima": (0, -1), "baixo": (0, 1), "esquerda": (-1, 0), "direita": (1, 0)}
MADEIRA_DA_CAIXA = "b86f50"   # as cores e o X de caixa.png
LUZ_DA_CAIXA = "ead4aa"


def disco(cx, cy, r):
    pts = set()
    for dy in range(-r, r + 1):
        w = int(math.floor(math.sqrt(r * r - dy * dy + r * 0.8)))
        for dx in range(-w, w + 1):
            pts.add((cx + dx, cy + dy))
    return pts


def lado_luz(x, y, cx, cy):
    """True se o pixel (na beirada) olha para cima/esquerda (pega luz)."""
    return (x - cx) + (y - cy) * 1.2 < 0


def seta(q, p, d, cor, sombra=None):
    """Triangulo apontando para d com a ponta em p (como _seta de scripts/interface/toque/desenho_toque_reserva.gd)."""
    lado = (-d[1], d[0])
    for i, j in ((i, j) for i in range(4) for j in range(-i, i + 1)):
        mx, my = p[0] - d[0] * i, p[1] - d[1] * i
        x, y = mx + lado[0] * j, my + lado[1] * j
        c = cor
        if sombra and (i == 3 or j == i and lado[0] + lado[1] > 0 or j == -i and lado[0] + lado[1] < 0):
            c = sombra if i == 3 else cor
        put(q, x, y, c)


def dpad_cruz():
    cx, cy = DPAD_C
    b, l = DPAD_B, DPAD_L
    pts = set()
    for y in range(cy - l, cy + l + 1):
        for x in range(cx - b - l, cx + b + l + 1):
            pts.add((x, y))
    for y in range(cy - b - l, cy + b + l + 1):
        for x in range(cx - l, cx + l + 1):
            pts.add((x, y))
    # pontas arredondadas (tira os cantos de fora dos 4 bracos)
    for (x, y) in list(pts):
        ex = abs(x - cx) == b + l
        ey = abs(y - cy) == b + l
        if (ex and abs(y - cy) == l) or (ey and abs(x - cx) == l):
            pts.discard((x, y))
    return pts


def braco_pts(d):
    cx, cy = DPAD_C
    b, l = DPAD_B, DPAD_L
    pts = set()
    for k, j in product(range(l + 1, b + l), range(-(l - 2), l - 1)):
        if d[0]:
            pts.add((cx + d[0] * k, cy + j))
        else:
            pts.add((cx + j, cy + d[1] * k))
    return pts


def dpad_solto():
    q = vazio(48, 48)
    cruz = dpad_cruz()
    pinta(q, cruz, MOLDURA, 0, 1)                    # sombra embaixo
    pinta(q, cruz, MOLDURA)
    dentro = cruz - borda_de(cruz)
    aro = borda_de(dentro)
    cx, cy = DPAD_C
    for (x, y) in dentro:
        cor = NOITE
        if (x, y) in aro:
            cor = CINZA if lado_luz(x, y, cx, cy) else NOITE_L
        put(q, x, y, cor)
    # covinha no meio
    for (x, y) in disco(cx, cy, 3):
        put(q, x, y, MOLDURA if (x - cx) + (y - cy) < 0 else NOITE_L)
    for (x, y) in disco(cx, cy, 2):
        put(q, x, y, NOITE)
    for d in DIRS.values():
        ponta = (cx + d[0] * (DPAD_B + DPAD_L - 4), cy + d[1] * (DPAD_B + DPAD_L - 4))
        seta(q, ponta, d, CINZA_L, CINZA)
    return q


def dpad_braco(nome):
    d = DIRS[nome]
    q = vazio(48, 48)
    cx, cy = DPAD_C
    pts = braco_pts(d)
    for (x, y) in pts:
        cor = CINZA_E
        if (x, y) in borda_de(pts):
            cor = CINZA if lado_luz(x, y, cx + d[0] * 16, cy + d[1] * 16) else NOITE_L
        put(q, x, y, cor)
    ponta = (cx + d[0] * (DPAD_B + DPAD_L - 4), cy + d[1] * (DPAD_B + DPAD_L - 4))
    seta(q, ponta, d, BRANCO, CINZA_L)
    return q


def _cor_do_disco(x, y, cx, cy, r, aro, apertado):
    if (x, y) in aro:
        if apertado:
            return BRANCO if lado_luz(x, y, cx, cy) else CINZA
        return CINZA_L if lado_luz(x, y, cx, cy) else CINZA_E
    if apertado:
        return CINZA_E if y < cy - r // 3 else NOITE_L
    return NOITE_L if y < cy - r // 3 else NOITE


def _icone_pulo(q, cx, cy, apertado):
    """Seta para cima com haste (a de desenho_toque_reserva.gd), sombra do lado direito/baixo."""
    cor, somb = (AMAR_L, BRANCO) if apertado else (AMAR, LARANJA)
    for i, j in ((i, j) for i in range(5) for j in range(-i, i + 1)):
        put(q, cx + j, cy - 7 + i, cor if j < i else somb)
    for y, x in product(range(cy - 2, cy + 6), range(cx - 1, cx + 2)):
        put(q, x, y, somb if (x == cx + 1 or y == cy + 5) else cor)
    if apertado:
        put(q, cx, cy - 7, BRANCO)
        put(q, cx - 1, cy - 6, BRANCO)


def _cor_da_caixa(x, y):
    if x in (0, 8) or y in (0, 8):
        return MARROM_E
    if x == 1 or y == 1:
        return MAD_CLARA
    if x == 7 or y == 7:
        return MARROM
    if x == y or x + y == 8:
        return MAD_CLARA
    return MADEIRA_DA_CAIXA


def _icone_caixa(q, cx, cy, apertado):
    """Caixinha de madeira 9x9 (o botao de pegar)."""
    ox, oy = cx - 4, cy - 4
    for y, x in product(range(9), range(9)):
        put(q, ox + x, oy + y, _cor_da_caixa(x, y))
    if apertado:
        for x in range(1, 8):
            put(q, ox + x, oy + 1, LUZ_DA_CAIXA)


def botao_redondo(r, apertado, icone):
    q = vazio(32, 32)
    cx, cy = 16, 15 + (1 if apertado else 0)
    if not apertado:
        pinta(q, disco(cx, cy + 1, r), MOLDURA)
    corpo = disco(cx, cy, r)
    pinta(q, corpo, MOLDURA)
    dentro = disco(cx, cy, r - 1)
    aro = borda_de(dentro)
    for (x, y) in dentro:
        put(q, x, y, _cor_do_disco(x, y, cx, cy, r, aro, apertado))
    if icone == "pulo":
        _icone_pulo(q, cx, cy, apertado)
    else:
        _icone_caixa(q, cx, cy, apertado)
    return q


def botao_pausa(apertado):
    q = vazio(32, 32)
    ox, oy = 8, 8 + (1 if apertado else 0)
    corpo = rr(16, 15, 2)
    if not apertado:
        pinta(q, corpo, MOLDURA, ox, oy + 1)
    pinta(q, corpo, MOLDURA, ox, oy)
    dentro = rr(14, 13, 1)
    for (x, y) in dentro:
        if y == 0 or x == 0:
            cor = BRANCO if apertado else CINZA_L
        elif y == 12 or x == 13:
            cor = CINZA if apertado else CINZA_E
        else:
            cor = CINZA_E if apertado else NOITE
        put(q, x + ox + 1, y + oy + 1, cor)
    barra = BRANCO if apertado else CINZA_L
    for bx in (5, 9):
        for y in range(4, 11):
            put(q, ox + bx, oy + y, barra)
            put(q, ox + bx + 1, oy + y, CINZA if not apertado else CINZA_L)
    return q


def botoes_toque():
    linha1 = [dpad_solto()] + [dpad_braco(n) for n in ("cima", "baixo", "esquerda", "direita")]
    linha2 = [botao_redondo(15, False, "pulo"), botao_redondo(15, True, "pulo"),
              botao_redondo(11, False, "pega"), botao_redondo(11, True, "pega"),
              botao_pausa(False), botao_pausa(True)]
    im = Image.new("RGBA", (240, 80), (0, 0, 0, 0))
    im.alpha_composite(tira(linha1), (0, 0))
    im.alpha_composite(tira(linha2), (0, 48))
    return im, linha1, linha2
