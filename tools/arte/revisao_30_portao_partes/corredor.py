"""Corredor atras das folhas (lote 35, portao em 1o plano): um tunel com profundidade em vez de
um retangulo chapado. Ponto de fuga no meio do vao; as paredes de lado (fiadas convergindo e
pilares cada vez mais juntos) fecham ate a boca do fundo, onde uma portinha distante e quente (a
escada do topo) fica acesa; no chao o tapete vermelho da torre some na distancia."""
import math
from itertools import product

from revisao_30_portao_partes.cores import (ESC, MAD_FUNDO, MAD_SOMBRA, OURO, P_SOMBRA, REJ, TAP,
                                            TAP_BEIRA, TAP_SOMBRA)
from revisao_30_portao_partes.medidas import CHAO, VAO, VAO_X0, VAO_X1

FUGA = (23.5, 41.0)               # ponto de fuga (centro de pixel)
FUNDO_X0, FUNDO_X1 = 16, 31       # boca do fundo do corredor
FUNDO_Y0, FUNDO_Y1 = 29, 52       # topo e chao da boca do fundo
PERTO = CHAO - 1                  # ultima linha do chao (62)


def abre(f):
    """Fracao de abertura (0..1) das folhas: fechadas ate o 8, abrem do 9 ao 15."""
    if f <= 8:
        return 0.0
    t = (f - 8) / 7.0
    return 0.45 * t + 0.55 * (1 - math.cos(math.pi * t)) / 2


def _fracao_da_parede(xc):
    """Fracao do caminho entre a beira do vao (0) e a boca do fundo (1); 0 no meio."""
    if xc < FUNDO_X0:
        return (FUNDO_X0 - xc) / (FUNDO_X0 - VAO_X0)          # parede esquerda
    if xc > FUNDO_X1 + 1:
        return (xc - FUNDO_X1 - 1) / (VAO_X1 + 1 - FUNDO_X1 - 1)  # parede direita
    return 0.0


def _cor_do_chao(y, xc):
    """Chao em perspectiva: faixas mais claras perto, tapete no meio."""
    t = (y - FUNDO_Y1) / float(PERTO - FUNDO_Y1)   # 0 longe .. 1 perto
    meio = 4.0 + 5.0 * t                            # meia largura do tapete
    dx = abs(xc - 24.0)
    if dx > meio:
        cor = P_SOMBRA if t > 0.6 else REJ
    elif dx > meio - 1.0:
        cor = TAP_BEIRA if t > 0.5 else TAP_SOMBRA   # barra dourada apagada
    else:
        cor = TAP if t > 0.25 else TAP_SOMBRA
    if y in (FUNDO_Y1 + 3, FUNDO_Y1 + 7) and cor in (P_SOMBRA, REJ):
        cor = ESC if cor == REJ else REJ               # juntas transversais
    return cor


def _cor_da_parede(y, xc, fl, topo, chao):
    """Paredes de lado: fiadas que convergem para o ponto de fuga e pilares."""
    cor = REJ
    if any(abs(y + 0.5 - (topo + h * (chao - topo))) < 0.5 for h in (0.25, 0.5, 0.75)):
        cor = ESC
    if round(fl * 10) in (10, 6, 3) and abs(fl * 10 - round(fl * 10)) < 0.3:
        cor = P_SOMBRA if xc < 24 else ESC      # quina dos pilares (luz da esquerda)
    if abs(y + 0.5 - topo) < 0.75 or abs(y + 0.5 - chao) < 0.75:
        cor = ESC                               # aresta teto/parede e parede/chao
    return cor


def _cor_do_corredor(x, y):
    xc = x + 0.5
    fl = _fracao_da_parede(xc)
    topo = FUNDO_Y0 - fl * (FUNDO_Y0 - 16)       # linha do teto descendo para a boca
    chao = FUNDO_Y1 + fl * (PERTO - FUNDO_Y1)    # linha do chao subindo para a boca
    if y >= chao - 0.01 and y >= FUNDO_Y1:
        return _cor_do_chao(y, xc)
    if fl > 0.0 and topo <= y < chao:
        return _cor_da_parede(y, xc, fl, topo, chao)
    return ESC                                   # teto e o fundo escuro


def _portinha(px):
    """A boca do fundo: portinha distante acesa (calor da escada do topo)."""
    for y, x in product(range(FUNDO_Y0 + 9, FUNDO_Y1), range(21, 27)):
        if y == FUNDO_Y0 + 9 and x in (21, 26):
            continue  # canto do arco
        borda = x in (21, 26) or y == FUNDO_Y0 + 9 or (y == FUNDO_Y0 + 10 and x in (22, 25))
        px[(x, y)] = MAD_FUNDO if borda else MAD_SOMBRA
    for (x, y) in ((23, FUNDO_Y1 - 4), (24, FUNDO_Y1 - 4), (23, FUNDO_Y1 - 5)):
        px[(x, y)] = OURO[2]                            # a tocha la longe
    px[(24, FUNDO_Y1 - 5)] = OURO[1]
    px[(23, FUNDO_Y1 - 6)] = OURO[0]
    for x in range(21, 27):
        px[(x, FUNDO_Y1 - 1)] = MAD_SOMBRA if 22 <= x <= 25 else MAD_FUNDO  # luz no chao


def corredor():
    px = {(x, y): _cor_do_corredor(x, y) for (x, y) in VAO}
    _portinha(px)
    return px
