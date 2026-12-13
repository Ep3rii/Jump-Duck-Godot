"""Ferragens da porta do terraco: as dobradicas compridas (cintas de ferro com rebites saindo das
ombreiras), o postigo gradeado no alto (mostra o ceu do poente), a placa da fechadura com o aro de
latao e os suportes do ferrolho."""
from itertools import product

from revisao_30_portao_partes.cores import (ESC, LINHA_MAD, MAD_LUZ, OURO, P_BRILHO, P_LUZ,
                                            P_SOMBRA, PEDRA, REJ)
from revisao_30_portao_partes.folhas import FERRO_Y
from revisao_30_portao_partes.medidas import VAO, VAO_X0, VAO_X1
from revisao_37_porta_terraco_partes.cores import CEU_LARANJA, CEU_OURO, CEU_SALMAO
from revisao_37_porta_terraco_partes.tabuas import u_da_coluna

DOBRADICAS_Y = (13, 51)            # 1a linha de cada cinta de ferro (3 linhas + sombra)
CINTA_U = 13                       # ate onde a cinta vai (a ponta fica em u + 1)
REBITES_U = (2, 7, 12)
POSTIGO = (19, 18, 28, 28)         # (x0, y0, x1, y1) da moldura do postigo
GRADE_X = (22, 25)                 # barras verticais do postigo
GRADE_Y = 23                       # barra deitada do postigo
FECH = (19, 35, 28, 43)            # placa da fechadura (o buraco fica em (23..24, 37..40))
BURACO = ((23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39), (23, 40), (24, 40))


def _dobradica(px, y0):
    """Cinta de ferro saindo de cada ombreira ate perto do meio, com rebites e a ponta afinada."""
    for (x, y) in VAO:
        u, _ = u_da_coluna(x)
        if u <= CINTA_U and y0 <= y <= y0 + 2:
            px[(x, y)] = (P_LUZ, PEDRA, P_SOMBRA)[y - y0]
        elif u <= CINTA_U + 1 and y == y0 + 3:
            px[(x, y)] = REJ                    # sombra da cinta na madeira
        elif u == CINTA_U + 1 and y == y0 + 1:
            px[(x, y)] = P_SOMBRA               # a ponta
    for (x, y) in VAO:
        u, _ = u_da_coluna(x)
        if u in REBITES_U and y == y0 + 1:
            px[(x, y)] = P_BRILHO


def _cor_do_postigo(x, y):
    """Moldura de madeira, grade de ferro e o ceu do poente visto pelo postigo."""
    x0, y0, x1, y1 = POSTIGO
    if x in (x0, x1) or y in (y0, y1):
        return LINHA_MAD
    if y == y1 - 1:
        return MAD_LUZ                          # peitoril
    if x in GRADE_X or y == GRADE_Y:
        return P_LUZ if y == y0 + 1 else P_SOMBRA
    if y < y0 + 3:
        return CEU_SALMAO
    return CEU_LARANJA if y < y0 + 6 else CEU_OURO


def _postigo(px):
    x0, y0, x1, y1 = POSTIGO
    for y, x in product(range(y0, y1 + 1), range(x0, x1 + 1)):
        if (x in (x0, x1)) and (y in (y0, y1)):
            continue                            # cantos arredondados
        px[(x, y)] = _cor_do_postigo(x, y)


def aro_da_fechadura():
    """Aro de latao da placa, em volta e em ordem (para o brilho girar)."""
    x0, y0, x1, y1 = FECH
    aro = [(x, y0 + 1) for x in range(x0 + 1, x1)]
    aro += [(x1 - 1, y) for y in range(y0 + 2, y1)]
    aro += [(x, y1 - 1) for x in range(x1 - 2, x0, -1)]
    aro += [(x0 + 1, y) for y in range(y1 - 2, y0 + 1, -1)]
    return aro


ARO = aro_da_fechadura()


def _cor_da_placa(x, y):
    """Placa de ferro preto com aro de latao; None nos cantos (arredondados)."""
    x0, y0, x1, y1 = FECH
    if (x in (x0, x1)) and (y in (y0, y1)):
        return None
    if x in (x0, x1) or y in (y0, y1):
        return ESC
    if (x, y) in ARO:
        return OURO[1] if (x == x0 + 1 or y == y0 + 1) else OURO[2]
    return P_SOMBRA if (x == x0 + 2 or y == y0 + 2) else REJ


def _fechadura(px):
    x0, y0, x1, y1 = FECH
    for y, x in product(range(y0, y1 + 1), range(x0, x1 + 1)):
        cor = _cor_da_placa(x, y)
        if cor is not None:
            px[(x, y)] = cor
    for q in BURACO:
        px[q] = ESC
    px[(23, 37)] = OURO[0]                      # beira de cima do buraco pega a luz


def _suportes(px):
    """Suportes de ferro do ferrolho (ficam na porta mesmo sem a barra)."""
    for ax in (VAO_X0 + 3, VAO_X1 - 3):
        for y, x in product((FERRO_Y - 1, FERRO_Y + 4), (ax - 1, ax, ax + 1)):
            px[(x, y)] = REJ
        for y in range(FERRO_Y - 1, FERRO_Y + 5):
            px[(ax - 2, y)] = ESC
            px[(ax + 2, y)] = ESC


def ferragens(px):
    """Pinta todas as ferragens sobre as tabuas (altera px)."""
    for y0 in DOBRADICAS_Y:
        _dobradica(px, y0)
    _postigo(px)
    _fechadura(px)
    _suportes(px)
