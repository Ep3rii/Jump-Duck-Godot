"""Porta do trono: medidas, o vao das folhas e o batente de blocos de pedra em arco."""
import math
from itertools import product

from torre_rei_partes.cores import ESC, OURO, OURO_C, PEDRA, REJ, RUBI
from torre_rei_partes.mascaras import V4, borda_fora, pinta, relevo

PW, PH = 64, 96
ARCO_Y = 30                      # onde o arco encontra os batentes
VAO_X0, VAO_X1 = 7, 56           # o vao (folhas) vai de 7 a 56; esquerda 7..31, direita 32..56
CHAO_Y = PH - 1


def _no_vao(x, y):
    if not (VAO_X0 <= x <= VAO_X1 and 14 <= y <= CHAO_Y):
        return False
    if y >= ARCO_Y:
        return True
    return ((x + 0.5 - 32) / 25.0) ** 2 + ((y + 0.5 - ARCO_Y) / 16.0) ** 2 <= 1.0


VAO = {(x, y) for x in range(PW) for y in range(PH) if _no_vao(x, y)}


def _batente():
    """Batente de blocos de pedra em arco, com pedra de fecho (rubi) no alto. Desenhado por cima
    das folhas (elas abrem para tras dele)."""
    ids = {}
    for y, x in product(range(PH), range(PW)):
        if (x, y) in VAO:
            continue
        bloco = _bloco_do_batente(x, y)
        if bloco is not None:
            ids[(x, y)] = bloco
    for y, x in product(range(3, 17), range(28, 36)):       # pedra de fecho, saltando 1 px acima do arco
        if (x, y) not in VAO and not (y == 3 and x in (28, 35)):
            ids[(x, y)] = ("fecho",)
    return ids


def _bloco_do_batente(x, y):
    """Id do bloco de pedra do pixel (None = fora do batente)."""
    if y < ARCO_Y:
        if ((x + 0.5 - 32) / 32.0) ** 2 + ((y + 0.5 - ARCO_Y) / 26.0) ** 2 > 1.0:
            return None
        ang = math.atan2(-(y + 0.5 - ARCO_Y) / 21.0, (x + 0.5 - 32) / 28.5)
        return ("a", min(6, int(ang / (math.pi / 7))))
    if y >= PH - 7:
        return ("b", x < 32)
    lado = x < 32
    k = (y - ARCO_Y + (0 if lado else 4)) // 8
    return ("j", lado, k)


BATENTE = _batente()


def pinta_batente(qd):
    F = set(BATENTE)
    for (x, y), i in BATENTE.items():
        viz = [(x + dx, y + dy) for dx, dy in V4]
        if any(p not in F and p not in VAO for p in viz) or any(p in VAO for p in viz):
            cor = ESC
        elif ((x + 1, y) in F and BATENTE[(x + 1, y)] != i) or \
                ((x, y + 1) in F and BATENTE[(x, y + 1)] != i):
            cor = REJ
        elif BATENTE.get((x - 1, y)) != i or BATENTE.get((x, y - 1)) != i:
            cor = PEDRA[0]
        elif BATENTE.get((x + 1, y)) != i or BATENTE.get((x, y + 1)) != i \
                or BATENTE.get((x + 2, y)) != i or BATENTE.get((x, y + 2)) != i:
            cor = PEDRA[2]
        else:
            cor = PEDRA[1]
        qd[y][x] = cor
    # rubi na pedra de fecho, num engaste de ouro
    eng = {(x, y) for x in range(30, 34) for y in range(7, 11)} - {(30, 7), (33, 7), (30, 10), (33, 10)}
    relevo(qd, eng, OURO)
    pinta(qd, borda_fora(eng), OURO_C)
    pinta(qd, [(31, 8)], RUBI[3])
    pinta(qd, [(32, 8), (31, 9)], RUBI[1])
    pinta(qd, [(32, 9)], RUBI[0])
