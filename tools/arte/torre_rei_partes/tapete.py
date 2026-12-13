"""Tapete (16 quadros 16x8): trecho vermelho com barra dourada que emenda com ele mesmo; um
brilho dourado corre na barra (tambem emenda no tempo)."""
from torre_rei_partes.cores import BRANCO, OURO, VERM, VERM_C
from torre_rei_partes.mascaras import N, vazio

W, H = 16, 8


def tapete():
    return [_quadro_tapete(f) for f in range(N)]


def _quadro_tapete(f):
    qd = vazio(W, H)
    for x in range(W):
        _coluna_tapete(qd, x)
    # brilho dourado correndo na barra (1 px por quadro: emenda no espaco e no tempo)
    for k, (yy, off) in enumerate(((1, 0), (2, -1), (1, 1), (6, 3), (6, 4))):
        x = (f + off) % W
        if yy == 1:
            qd[yy][x] = BRANCO
        elif yy == 2:
            qd[yy][x] = OURO[0]
        else:
            qd[yy][x] = OURO[0] if k == 3 else BRANCO
    return qd


def _coluna_tapete(qd, x):
    qd[0][x] = VERM_C
    qd[1][x] = OURO[0]
    qd[2][x] = OURO[2]
    qd[3][x] = VERM[0]
    qd[4][x] = VERM[1]
    qd[5][x] = VERM[2]
    qd[6][x] = OURO[1]
    qd[7][x] = VERM_C
    m = x % 8                        # losangos no pano (repetem a cada 8)
    if m == 4:
        qd[3][x] = VERM[1]
        qd[4][x] = OURO[1]
        qd[5][x] = VERM[1]
    elif m in (3, 5):
        qd[4][x] = VERM[2]
    if x % 4 == 1:                   # franjinha/costura na barra de baixo
        qd[6][x] = OURO[2]
