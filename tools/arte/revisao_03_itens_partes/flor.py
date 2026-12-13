"""Rosa plantada (16 quadros): a base do caule fica em (7, 15) em todos os quadros. A cabeca
balanca (x de -1 a +1 e sobe 1 px nos extremos), o caule curva junto, as duas folhas abanam com
fases proprias e uma estrelinha gira em volta da cabeca (passa por tras no alto)."""
import math

from revisao_03_itens_partes.cores import (AMAR, BRANCO, CONT, CONT_F, VERDE, VERDE_E, VERDE_L,
                                           VERM, VERM_L, VERM_S, VERM_V)
from revisao_03_itens_partes.quadros import N, contorno, cruz
from torre_rei_partes.mascaras import borda_fora, vazio

CABECA = [".LLR.",       # botao de rosa 5x4 (o contorno 3e2731 entra em volta)
          "LRRRS",
          "RRSSS",
          ".SSS."]
COR_CABECA = {"L": VERM_L, "R": VERM_V, "S": VERM_S}


def flor():
    return [_quadro_flor(q) for q in range(N)]


def _quadro_flor(q):
    p = 2 * math.pi * q / N
    s = math.sin(p)
    hx = int(round(1.3 * s))
    hy = -1 if abs(s) > 0.8 else 0
    topo = 8 + hy                       # linha do calice
    qd = vazio(16, 16)
    verde = _verde(p, hx, topo)
    for (x, y), cc in verde.items():
        qd[y][x] = cc
    # luz no caule: um px claro na curva
    contorno(qd, CONT_F, sem_baixo=True)
    for (x, y), cc in verde.items():
        qd[y][x] = cc
    cx = 7 + hx
    ox, oy = cx - 2, topo - 4
    cab = _cabeca(ox, oy, p)
    th = 2 * math.pi * q / N + 0.6
    ex, ey = cx + int(round(5.2 * math.cos(th))), oy + 2 + int(round(3.4 * math.sin(th)))
    tam = (0, 1, 1, 0)[q % 4]
    atras = math.sin(th) < -0.2
    if atras:
        cruz(qd, ex, ey, tam, BRANCO, AMAR)
    for (x, y) in borda_fora(set(cab)):
        if 0 <= x < 16 and 0 <= y < 16 and (qd[y][x] is None or (x, y) not in verde or
                                             y < topo):
            # metade de baixo do botao: as sepalas (contorno verde-escuro da vegetacao)
            qd[y][x] = CONT_F if y >= oy + 3 else CONT
    for (x, y), cc in cab.items():
        qd[y][x] = cc
    if not atras:
        cruz(qd, ex, ey, tam, BRANCO if tam else AMAR, AMAR)
    return qd


def _caule_x(verde, y):
    return [x for (x, yy) in verde if yy == y][0]


def _verde(p, hx, topo):
    """Caule (curva: a parte de cima acompanha a cabeca), folhas e calice."""
    verde = {}
    for y in range(topo, 16):
        t = (15 - y) / float(15 - topo)
        x = 7 + int(round(hx * t * t))
        verde[(x, y)] = VERDE
    # folhas: tres pixels cada, a ponta subindo/descendo com fase propria
    fe = int(round(math.sin(p - 1.3)))
    fd = int(round(math.sin(p - 2.6)))
    xe = _caule_x(verde, 11)
    verde[(xe - 1, 11)] = VERDE
    verde[(xe - 2, 11 if fe >= 0 else 10)] = VERDE_L
    verde[(xe - 3, 10 + (1 if fe > 0 else 0) - (1 if fe < 0 else 0))] = VERDE_L
    xd = _caule_x(verde, 12)
    verde[(xd + 1, 12)] = VERDE
    verde[(xd + 2, 12 if fd >= 0 else 11)] = VERDE_L
    verde[(xd + 3, 11 + (1 if fd > 0 else 0) - (1 if fd < 0 else 0))] = VERDE
    # calice (3 px, verde escuro nas pontas)
    cx = 7 + hx
    verde[(cx - 1, topo)] = VERDE_E
    verde[(cx, topo)] = VERDE
    verde[(cx + 1, topo)] = VERDE_E
    return verde


def _cabeca(ox, oy, p):
    """Cabeca 5x4 com contorno proprio; a luz troca de lado com o balanco."""
    s = math.sin(p)
    cab = {(ox + i, oy + j): COR_CABECA[ch]
           for j, linha in enumerate(CABECA) for i, ch in enumerate(linha) if ch != "."}
    if s < -0.3:                         # inclinada para a esquerda: a luz pega mais em cima
        cab[(ox + 3, oy)] = VERM_L
    elif s > 0.3:
        cab[(ox + 1, oy + 1)] = VERM_L
    if math.cos(p) > 0.5:                # abrindo: o miolo aparece
        cab[(ox + 2, oy + 1)] = VERM
    elif math.cos(p) < -0.5:
        cab[(ox + 2, oy + 2)] = VERM
    return cab
