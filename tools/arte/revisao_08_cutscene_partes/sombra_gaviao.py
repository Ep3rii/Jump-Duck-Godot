"""Sombra do gaviao no chao (48x8, 16 quadros).

Silhueta achatada de ave vista de baixo (cabeca para a esquerda, que e para onde ela passa):
corpo no meio e as asas abrindo/fechando com o voo; miolo 193c3e cheio e a beirada em
pontilhado (xadrez de 1 px), sem contorno."""
import math
from itertools import product

from revisao_08_cutscene_partes.cores import CONT_F
from revisao_08_cutscene_partes.grade import N, vazio

SOMBRA_COR = CONT_F
# pontas do bico e da cauda em leque (miolo cheio)
PONTAS = ((14, 3), (15, 3), (15, 4), (33, 2), (34, 2), (33, 5), (34, 5), (33, 3), (33, 4))


def _corpo(cel):
    """Corpo: elipse com a cabeca a esquerda e a cauda em leque a direita."""
    for x, y in product(range(16, 33), range(8)):
        t = (x - 24) / 8.5
        if abs(t) > 1:
            continue
        hh = 2.1 * math.sqrt(1 - t * t)
        if abs(y - 3.5) <= hh + 0.25:
            cel[(x, y)] = 2
    for (x, y) in PONTAS:
        cel[(x, y)] = 2


def _faixa_asa(cel, x, f, esp, yc):
    for y in range(8):
        d = abs(y - yc)
        if d <= esp / 2 + 0.2:
            cel.setdefault((x, y), 2 if (f < 0.72 and d <= esp / 2 - 0.3) else 1)


def _asas(cel, meia, ponta):
    """Asas: grossas na raiz, finas na ponta."""
    n = int(round(meia))
    for lado, i in product((-1, 1), range(1, n + 1)):
        x = 24 + lado * (3 + i) - (1 if lado < 0 else 0)
        if not 0 <= x < 48:
            continue
        f = i / max(1, n)
        esp = 3.6 * (1 - f) + 0.8
        yc = 3.5 + ponta * f * f
        _faixa_asa(cel, x, f, esp, yc)


def _quadro(q):
    fi = 2 * math.pi * q / N
    aberta = 0.5 + 0.5 * math.cos(fi)           # 1 = asas esticadas, 0 = no alto/embaixo
    meia = 7 + aberta * 15                      # meia envergadura (px)
    ponta = -1.6 * math.sin(fi)                 # ponta da asa sobe/desce (achatada)
    cel = {}
    _corpo(cel)
    _asas(cel, meia, ponta)
    g = vazio(48, 8)
    for (x, y), k in cel.items():
        if k == 2 or (x + y + q) % 2 == 0:  # beirada em pontilhado (o xadrez anda com o voo)
            g[y][x] = SOMBRA_COR
    return g


def sombra_gaviao():
    return [_quadro(q) for q in range(N)]
