"""O que aparece atras da porta aberta: o TERRACO a ceu aberto no alto da torre, no por do sol.
Ceu em faixas (roxo em cima, ouro no horizonte, com pontilhado Bayer de 2 linhas entre elas),
duas nuvens tingidas por baixo, o sol baixo atras das ameias do parapeito (em contraluz, com a
beira de cima acesa) e o piso de pedra do terraco em perspectiva, com o caminho de luz do sol."""
import math

from revisao_30_portao_partes.cores import BRANCO, ESC, P_LUZ, P_SOMBRA, PEDRA, REJ
from revisao_30_portao_partes.medidas import CHAO, VAO
from revisao_37_porta_terraco_partes.cores import (CEU_ALTO, CEU_CLARO, CEU_LARANJA, CEU_OURO,
                                                   CEU_ROSA, CEU_SALMAO, NUVEM, NUVEM_LUZ)

BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
# (primeira linha, cor) de cada faixa do ceu
FAIXAS = ((0, CEU_ALTO), (14, CEU_ROSA), (21, CEU_SALMAO), (28, CEU_LARANJA), (35, CEU_OURO))
MISTURA = 2                        # linhas pontilhadas antes de cada faixa nova
SOL = (30.0, 40.0, 4.6)            # centro x, centro y e raio do sol
NUVENS = ((14.0, 17.5, 7.5, 1.8), (33.0, 26.5, 5.0, 1.3))  # centro x, centro y, raio x, raio y
AMEIA_Y, MURETA_Y, PISO_Y = 41, 45, 51  # topo das ameias, topo da mureta e 1a linha do piso
FUGA_X, FUGA_Y = 24.0, 44.0         # ponto de fuga das juntas do piso


def _cor_do_ceu(x, y):
    """Faixa do ceu na linha y; nas MISTURA linhas antes da proxima, pontilhado com ela."""
    for i, (y0, cor) in enumerate(FAIXAS):
        prox = FAIXAS[i + 1] if i + 1 < len(FAIXAS) else None
        if prox is not None and y >= prox[0]:
            continue
        if prox is not None and y >= prox[0] - MISTURA:
            frac = (y - (prox[0] - MISTURA) + 1) / (MISTURA + 1.0)
            return prox[1] if BAYER[y % 4][x % 4] < frac * 16 else cor
        return cor
    return FAIXAS[-1][1]


def _nuvem(x, y):
    """Cor da nuvem em (x, y), ou None: clara em cima e ouro na beira de baixo (luz do sol)."""
    for cx, cy, rx, ry in NUVENS:
        dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
        if dx * dx + dy * dy > 1.0:
            continue
        if y + 0.5 > cy + ry * 0.4:
            return CEU_OURO
        return NUVEM_LUZ if dx < -0.2 and dy < 0 else NUVEM
    return None


def _ceu(x, y):
    d = math.hypot(x + 0.5 - SOL[0], y + 0.5 - SOL[1])
    if d <= SOL[2] - 1.6:
        return BRANCO
    if d <= SOL[2]:
        return CEU_CLARO
    return _nuvem(x, y) or _cor_do_ceu(x, y)


def _ameia(x):
    """A coluna x tem ameia (merlao) no topo do parapeito?"""
    return (x - 4) % 7 < 4


def _parapeito(x, y):
    """Parapeito em contraluz: pedra na sombra, beira de cima acesa pelo poente."""
    topo = AMEIA_Y if _ameia(x) else MURETA_Y
    if y == topo:
        return CEU_SALMAO
    if y == PISO_Y - 1:
        return ESC                              # sombra no pe da mureta
    junta = y == MURETA_Y + 2 or (y < MURETA_Y + 2 and x % 7 == 0) or \
        (y > MURETA_Y + 2 and (x + 3) % 7 == 0)
    return REJ if junta else P_SOMBRA


def _piso(x, y):
    """Piso de pedra em perspectiva, com o caminho de luz do sol vindo do parapeito."""
    perto = (y - PISO_Y) / float(CHAO - 1 - PISO_Y)          # 0 longe .. 1 perto
    xc = x + 0.5
    if y in (PISO_Y + 2, PISO_Y + 5, PISO_Y + 9):
        return REJ                              # juntas de lado a lado
    passo = (xc - FUGA_X) / ((y + 0.5 - FUGA_Y) / 2.0)        # juntas que fogem para o horizonte
    if abs(passo - round(passo / 3.0) * 3.0) < 0.35:
        return REJ
    if abs(xc - SOL[0] + (perto * 3.0)) < 1.0 + perto * 2.5:
        return P_LUZ if perto > 0.3 else CEU_OURO             # reflexo do sol no piso
    return PEDRA if perto > 0.4 else P_SOMBRA


def _cor_do_terraco(x, y):
    if y >= PISO_Y:
        return _piso(x, y)
    if y >= MURETA_Y or (y >= AMEIA_Y and _ameia(x)):
        return _parapeito(x, y)
    return _ceu(x, y)


def terraco():
    """{(x, y): cor} para cada pixel do vao."""
    return {(x, y): _cor_do_terraco(x, y) for (x, y) in VAO}


TERRACO = terraco()
