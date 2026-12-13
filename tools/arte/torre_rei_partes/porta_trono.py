"""Porta dupla do trono (16 quadros 64x96): 0 = trancada; 1-3 = a fechadura brilha, gira e
solta; 4-15 = as folhas abrem para dentro; 15 = toda aberta."""
import math
from itertools import product

from torre_rei_partes.cores import ESC, ESCURECE, MADEIRA, REJ
from torre_rei_partes.mascaras import N, vazio
from torre_rei_partes.porta_batente import CHAO_Y, PH, PW, VAO, VAO_X0, VAO_X1, pinta_batente
from torre_rei_partes.porta_fechadura import pinta_estouro, pinta_fechadura
from torre_rei_partes.porta_folhas import FOLHA


def _abre(f):
    """Fracao de abertura (0..1) das folhas no quadro f (abrem do 4 ao 15)."""
    if f <= 3:
        return 0.0
    t = (f - 3) / 12.0
    return 0.5 * t + 0.5 * (1 - math.cos(math.pi * t)) / 2


def porta_trono_grande():
    return [_quadro_porta(f) for f in range(N)]


def _quadro_porta(f):
    qd = vazio(PW, PH)
    for x, y in VAO:                     # o escuro atras da porta (com um fio de chao)
        qd[y][x] = ESC if y < CHAO_Y - 3 else REJ
    th = _abre(f) * math.pi / 2
    larg = round(25 * math.cos(th))
    esc = 0 if th < math.radians(35) else (1 if th < math.radians(65) else 2)
    k = 0.22 * math.sin(th)              # o lado solto fica mais baixo (mais longe)
    for lado, i in product((True, False), range(larg)):
        _coluna_folha(qd, lado, i, larg, (esc, k))
    if f <= 2:
        pinta_fechadura(qd, f)
    pinta_estouro(qd, f)
    pinta_batente(qd)
    return qd


def _coluna_folha(qd, lado, i, larg, giro):
    """Coluna i da folha (lado True = esquerda) achatada na largura 'larg' pela perspectiva."""
    esc, k = giro
    cy = 58
    u = (i + 0.5) * 25.0 / larg  # 0 = dobradica
    ui = min(24, int(u))
    xs = VAO_X0 + i if lado else VAO_X1 - i
    xa = VAO_X0 + ui if lado else VAO_X1 - ui
    s = 1.0 - k * (u / 25.0)
    for y in range(PH):
        ya = int(math.floor(cy + (y + 0.5 - cy) / s))
        if (xs, y) not in VAO or (xa, ya) not in FOLHA:
            continue
        qd[y][xs] = _cor_folha(FOLHA[(xa, ya)], larg < 25 and ui == 24 and lado, esc)


def _cor_folha(cor, quina, esc):
    if quina:
        cor = MADEIRA[0]     # a quina da folha que abre pega luz
    for _ in range(esc):
        cor = ESCURECE.get(cor, cor)
    return cor
