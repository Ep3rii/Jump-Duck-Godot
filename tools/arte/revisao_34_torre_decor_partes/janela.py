"""Janela em arco com grade de ferro: ceu da noite com lua, estrelas piscando e nuvem passando."""
import math
from itertools import product

from revisao_34_torre_decor_partes.cores import (
    AZUL_ESC, BRANCO, CONT_P, FER, FER_BRILHO, FER_ESC, FER_LUZ, FER_PRETO, N)
from revisao_34_torre_decor_partes.grade import G

JAN_W, JAN_H = 24, 32
JAN_CX, JAN_CY = 11.5, 11.0
ESTRELAS = [(8, 9, 0), (14, 11, 5), (10, 16, 9), (7, 21, 3), (16, 19, 12), (12, 24, 7), (15, 6, 10)]
LUA = ((14, 7), (15, 7), (15, 8), (16, 8), (16, 9), (16, 10), (15, 11), (16, 11), (14, 12), (15, 12))
NUVEM = [".oooo..", "oOOOOoo", ".oooo.."]
BARRAS = (9, 12, 15)


def _vao(x, y):
    """Dentro do vao (abertura) da janela?"""
    if not (6 <= x <= 17 and 5 <= y <= 26):
        return False
    if y < JAN_CY:
        return math.hypot(x + 0.5 - JAN_CX - 0.5, y + 0.5 - JAN_CY) <= 6.2
    return True


def _pedra(g):
    """Pedra clara em arco (as aduelas no alto, blocos dos lados), como a pedra dos degraus."""
    for y, x in product(range(1, 27), range(2, 22)):
        if y < JAN_CY and math.hypot(x + 0.5 - JAN_CX - 0.5, y + 0.5 - JAN_CY) > 10.4:
            continue
        if _vao(x, y):
            continue
        if y <= 10:
            ang = math.atan2(y + 0.5 - JAN_CY, x + 0.5 - JAN_CX - 0.5)
            junta = abs(math.sin(ang * 3.0)) < 0.2
        else:
            junta = y % 5 == 0 or (x in (4, 19) and (y // 5) % 2 == 0)
        g.put(x, y, FER if junta else FER_LUZ)


def _luz_e_chanfro(g):
    for y in range(1, 27):                        # luz do lado esquerdo e sombra do direito
        linha = [x for x in range(JAN_W) if g.get(x, y) is not None]
        if not linha:
            continue
        if g.get(min(linha), y) == FER_LUZ:
            g.put(min(linha), y, FER_BRILHO)
        g.put(max(linha), y, FER)
    for y, x in product(range(5, 27), range(2, 22)):   # chanfro do vao: escuro em cima e a direita
        if g.get(x, y) is not None and (_vao(x + 1, y) or _vao(x, y + 1)):
            g.put(x, y, FER_ESC)
        elif g.get(x, y) is not None and _vao(x - 1, y):
            g.put(x, y, FER)
    g.rect(1, 27, 22, 27, FER_BRILHO)             # peitoril
    g.rect(1, 28, 22, 29, FER_LUZ)
    g.rect(2, 30, 21, 30, FER)


def _ceu(g):
    """Ceu da noite no vao (mais escuro no alto, em quadriculado na divisa)."""
    for y, x in product(range(5, 27), range(6, 18)):
        if not _vao(x, y):
            continue
        cor = FER_PRETO if y < 9 else AZUL_ESC
        if y in (9, 10) and (x + y) % 2 == 0:
            cor = FER_PRETO
        if y >= 22:
            cor = FER_ESC if y > 23 or (x + y) % 2 else AZUL_ESC
        g.put(x, y, cor)


def _lua_estrelas_nuvem(g, f):
    ceu = (FER_PRETO, AZUL_ESC, FER_ESC)
    for x, y in LUA:                              # lua minguante no alto a direita
        if _vao(x, y):
            g.put(x, y, FER_BRILHO if x < 16 else BRANCO)
    for sx, sy, fase in ESTRELAS:                  # estrelas piscando
        k = (f + fase) % N
        cor = BRANCO if k < 3 else (FER_BRILHO if k < 7 else (FER_LUZ if k < 11 else None))
        if cor is not None and _vao(sx, sy) and g.get(sx, sy) in ceu:
            g.put(sx, sy, cor)
    nuvem_x = f - 5                                # anda 1 px por quadro (entra e sai do vao)
    celulas = ((i, j, ch) for i, lin in enumerate(NUVEM) for j, ch in enumerate(lin))
    for i, j, ch in celulas:
        x, y = 6 + nuvem_x + j, 18 + i
        if ch != "." and _vao(x, y):
            g.put(x, y, FER if ch == "o" else FER_LUZ)


def _grade(g):
    """Grade de ferro escuro: tres barras de pe e uma travessa, com rebites."""
    for bx, y in product(BARRAS, range(5, 27)):
        if _vao(bx, y):
            g.put(bx, y, FER_ESC if y % 7 else FER)
    for x in range(6, 18):
        if _vao(x, 15):
            g.put(x, 15, FER)
            g.put(x, 16, FER_PRETO)
    for bx in BARRAS:
        g.put(bx, 15, FER_LUZ)


def janela_grade(f):
    g = G(JAN_W, JAN_H)
    _pedra(g)
    _luz_e_chanfro(g)
    _ceu(g)
    _lua_estrelas_nuvem(g, f)
    _grade(g)
    return g.contorna(CONT_P)
