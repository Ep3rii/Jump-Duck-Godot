"""As duas folhas de madeira fechadas: tabuas com veios, cintas de ferro com rebites, o escudo
com o brasao, a fechadura com aro dourado, as argolas e a barra do ferrolho."""
from itertools import product

from revisao_30_portao_partes.brasao import BR_X, BR_Y, BRASAO, ESCUDO_Y1, no_escudo
from revisao_30_portao_partes.cores import (ESC, LINHA_MAD, MAD, MAD_LUZ, MAD_SOMBRA, OURO,
                                            P_BRILHO, P_LUZ, P_SOMBRA, PEDRA, REJ)
from revisao_30_portao_partes.medidas import H, SEAM, V4, VAO, VAO_X0, VAO_X1, W

FECH = (19, 35, 28, 43)       # placa da fechadura (x0, y0, x1, y1)
BURACO = [(23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39), (23, 40), (24, 40)]
FERRO_Y = 45                  # ferrolho: linhas 45..48
CINTAS = (12, 52)             # cintas de ferro (2 linhas cada)


def aro_da_fechadura():
    """Aro dourado da fechadura, em volta e em ordem (para o brilho girar)."""
    x0, y0, x1, y1 = FECH
    aro = [(x, y0 + 1) for x in range(x0 + 1, x1)]
    aro += [(x1 - 1, y) for y in range(y0 + 2, y1)]
    aro += [(x, y1 - 1) for x in range(x1 - 2, x0, -1)]
    aro += [(x0 + 1, y) for y in range(y1 - 2, y0 + 1, -1)]
    return aro


BORDA_FECH = aro_da_fechadura()


def _cor_da_tabua(x, y):
    esq = x < SEAM
    u = x - VAO_X0 if esq else VAO_X1 - x       # 0 = dobradica .. 17 = meio
    if u in (5, 11):
        cor = LINHA_MAD                          # junta entre as tabuas
    elif u in (6, 12, 0):
        cor = MAD_LUZ                            # beira clara da tabua
    elif u in (4, 10, 16):
        cor = MAD_SOMBRA
    else:
        cor = MAD
    # veios: pontinhos escuros que nao se repetem em linha
    if cor == MAD and (x * 7 + y * 13) % 23 == 0:
        cor = MAD_SOMBRA
    if u == 17:
        cor = MAD_SOMBRA if esq else LINHA_MAD    # a fresta entre as folhas
    return cor


def _cinta(px, cy):
    """Cinta de ferro com rebites na linha cy."""
    for (x, y) in VAO:
        if y == cy:
            px[(x, y)] = PEDRA
        elif y == cy + 1:
            px[(x, y)] = P_SOMBRA
        elif y == cy + 2:
            px[(x, y)] = REJ if px.get((x, y)) else None
    for x in range(VAO_X0 + 2, VAO_X1, 5):
        if (x, cy) in VAO:
            px[(x, cy)] = P_BRILHO
            px[(x, cy + 1)] = P_LUZ


def _escudo(px):
    esc = {(x, y) for x in range(W) for y in range(H) if no_escudo(x, y)}
    for (x, y) in esc:
        borda = any((x + dx, y + dy) not in esc for dx, dy in V4)
        if borda:
            px[(x, y)] = ESC
        elif (x - 1, y) not in esc or (x, y - 1) not in esc or \
                (x - 2, y) not in esc and y < ESCUDO_Y1 - 4 or (x, y - 2) not in esc:
            px[(x, y)] = P_LUZ
        elif (x + 1, y) not in esc or (x, y + 1) not in esc or (x + 2, y) not in esc:
            px[(x, y)] = REJ
        else:
            px[(x, y)] = P_SOMBRA
    for (dx, dy), cor in BRASAO.items():
        px[(BR_X + dx, BR_Y + dy)] = cor


def _cor_da_fechadura(x, y):
    """Placa de ferro com aro dourado; None nos cantos (arredondados)."""
    x0, y0, x1, y1 = FECH
    if (x in (x0, x1)) and (y in (y0, y1)):
        return None
    if x in (x0, x1) or y in (y0, y1):
        return ESC
    if x == x0 + 1 or y == y0 + 1:
        return OURO[0]
    if x == x1 - 1 or y == y1 - 1:
        return OURO[2]
    return P_LUZ if (x == x0 + 2 or y == y0 + 2) else PEDRA


def _fechadura(px):
    x0, y0, x1, y1 = FECH
    for y, x in product(range(y0, y1 + 1), range(x0, x1 + 1)):
        cor = _cor_da_fechadura(x, y)
        if cor is not None:
            px[(x, y)] = cor
    for q in BURACO:
        px[q] = ESC
    px[(22, 37)] = OURO[1]
    px[(25, 37)] = OURO[1]


def _argolas(px):
    """Argolas do ferrolho (ficam nas folhas mesmo sem a barra)."""
    for ax in (VAO_X0 + 3, VAO_X1 - 3):
        for y, x in product((FERRO_Y - 1, FERRO_Y + 4), (ax - 1, ax, ax + 1)):
            px[(x, y)] = REJ
        for y in range(FERRO_Y - 1, FERRO_Y + 5):
            px[(ax - 2, y)] = ESC
            px[(ax + 2, y)] = ESC


def folhas():
    """Textura das duas folhas fechadas, sem ferrolho: {(x, y): cor} para cada pixel do vao."""
    px = {(x, y): _cor_da_tabua(x, y) for (x, y) in VAO}
    for cy in CINTAS:
        _cinta(px, cy)
    _escudo(px)
    _fechadura(px)
    _argolas(px)
    return px


FOLHAS = folhas()


def ferrolho(px, recuo):
    """Barra de ferro atravessando as folhas, recuada 'recuo' px para dentro da parede esquerda."""
    cores = (P_LUZ, PEDRA, P_SOMBRA, REJ)
    for x in range(VAO_X0, VAO_X1 + 1 - recuo):
        for k, cor in enumerate(cores):
            px[(x, FERRO_Y + k)] = cor
        if (x - VAO_X0 + recuo) % 6 == 2:
            px[(x, FERRO_Y)] = P_BRILHO
    ponta = VAO_X1 - recuo
    if ponta >= VAO_X0:
        for k in range(4):
            px[(ponta, FERRO_Y + k)] = ESC  # a ponta da barra
