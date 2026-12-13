"""Tocha da parede da torre (16 quadros): chama cuja ponta sobe, desce e balanca."""
import math

from pixelkit.canvas import Canvas
from fundos_partes.contorno import contorna
from fundos_partes.cores import E
from fundos_partes.grade import amplia

FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ = E["be4a2f"], E["f77622"], E["feae34"], E["fee761"]
# (topo da chama, inclinacao da ponta) de cada quadro: vizinhos sempre com altura diferente
CHAMA = [(1, 0), (2, 1), (3, 0), (2, -1), (1, -1), (3, 1), (2, 0), (1, 1),
         (3, -1), (1, 0), (2, -1), (3, 0), (1, 1), (3, -1), (2, 1), (1, -1)]


def tocha(quadro):
    """Tocha de 16x32 px do jogo desenhada direto em pixels: cabo de madeira, aro de ferro escuro
    e chama cuja ponta sobe e desce 1-2 px e balanca; miolo amarelo afinando para cima."""
    W, H = 16, 32
    cv = Canvas(W, H)
    cabo = {(x, y) for x in range(6, 10) for y in range(15, 31)}
    for x, y in cabo:
        cv.px[y][x] = E["b86f50"] if x < 8 else E["733e39"]
    contorna(cv, cabo, E["3e2731"])
    camada = _camadas(_chama(*CHAMA[quadro]))
    cores = (FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ, FOGO_LUZ)
    for (x, y), k in camada.items():
        cv.px[y][x] = cores[k]
    aro = {(x, y) for x in range(4, 12) for y in range(13, 16)}
    for x, y in aro:
        cv.px[y][x] = E["5a6988"] if y == 14 else E["3a4466"]
    contorna(cv, aro, E["181425"])
    return amplia(cv)


def _chama(t, inc):
    """Chama: largura por linha do topo t (ponta) ate a linha 12 (encosta no aro)."""
    fogo = set()
    for y in range(t, 13):
        rel = (y - t) / float(12 - t)
        hw = 0.6 + 3.4 * math.sin(min(1.0, rel * 1.25) * math.pi / 2)
        meio = 8 + inc * (1 - rel) * 1.5
        fogo.update((x, y) for x in range(3, 13) if abs(x + 0.5 - meio) <= hw)
    return fogo


def _camadas(fogo):
    """Camada de cada pixel por distancia a borda (a base continua dentro do aro)."""
    base = {(x, 13) for x in range(4, 12)}
    camada = {}
    atual = set(fogo)
    for k in range(4):
        viz = atual | base
        borda = {p for p in atual if any((p[0] + dx, p[1] + dy) not in viz
                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for p in borda:
            camada[p] = k
        atual -= borda
    for p in atual:
        camada[p] = 4
    return camada
