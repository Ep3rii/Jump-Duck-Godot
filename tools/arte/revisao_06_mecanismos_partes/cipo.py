"""cipo.png: trecho que emenda na vertical (y=0/15), folhas e flor balancando em fases diferentes."""
import math

from revisao_06_mecanismos_partes.cores import (BRANCO, FOLHA_C, N, OURO_L, VERDE, VERDE_E,
                                                VERDE_L, VERM, VERM_L, VERM_S)
from revisao_06_mecanismos_partes.grade import camada, put, vazio

# folha de cada pose -2..2: ponta caida .. erguida (desenho redesenhado, nao so deslocado)
FOLHA_FORMAS = {
    -2: ["....", "LL..", "LMM.", ".MMD", "..DD"],
    -1: ["....", "LLL.", "LMMM", "..DD", "...."],
    0: ["....", "LLLL", "MMMM", ".DDD", "...."],
    1: [".L..", "LLMM", "MMMD", "..D.", "...."],
    2: ["L...", "LLM.", ".MMM", "..DD", "...."],
}
FOLHA_CORES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E}


def _folha_cipo(lado, pose):
    """Folha de cipo em coordenadas locais (0,0 = peciolo no caule). lado -1 esquerda, 1 direita."""
    pontos = [(x, y, ch) for y, row in enumerate(FOLHA_FORMAS[pose]) for x, ch in enumerate(row)
              if ch in FOLHA_CORES]
    out = {}
    for x, y, ch in pontos:
        xx = x - 4 if lado < 0 else x + 1
        out[(xx, y - 2)] = FOLHA_CORES[ch]
    return out


def _caule_x(y):
    return 7 if (y // 4) % 2 == 0 else 8


def cipo():
    qs = []
    for q in range(N):
        t = 2 * math.pi * q / N
        g = vazio(16, 16)
        _caule(g)
        _folhas(g, t)
        _gavinha(g, t)
        _flor(g, t, q)
        qs.append(g)
    return qs


def _caule(g):
    """Caule de 2 px (luz a esquerda) com contorno 193c3e dos dois lados, emenda em y=0/15."""
    caule = {}
    for y in range(16):
        x = _caule_x(y)
        caule[(x, y)] = VERDE_L
        caule[(x + 1, y)] = VERDE
    camada(g, caule, FOLHA_C, sem_baixo=True, sem_cima=True)


def _folhas(g, t):
    # poses por seno com fases diferentes (pares (pose_a, pose_b) unicos nos 16)
    pa = int(round(2 * math.sin(t)))
    pb = int(round(2 * math.cos(t)))
    fa = {(_caule_x(3) - 1 + x, 3 + y): cor for (x, y), cor in _folha_cipo(-1, pa).items()}
    fb = {(_caule_x(11) + 2 + x, 11 + y): cor for (x, y), cor in _folha_cipo(1, pb).items()}
    camada(g, fa, FOLHA_C)
    camada(g, fb, FOLHA_C)


def _gavinha(g, t):
    """Gavinha enrolada (1 px) que estica e enrola."""
    gx = _caule_x(13) + 2
    estica = int(round(1.5 + 1.5 * math.sin(t + 1.0)))
    gav = [(gx, 14), (gx + 1, 14)][:1 + (estica > 0)]
    if estica >= 2:
        gav.append((gx + 2, 13))
    if estica >= 3:
        gav.append((gx + 2, 12))
    for p in gav:
        if g[p[1]][p[0]] is None:
            put(g, p[0], p[1], VERDE_E)


def _flor(g, t, q):
    """Flor de 3x3 a esquerda do caule, que balanca e gira de leve."""
    fx = _caule_x(7) - 3 + (1 if math.sin(t + 2.2) > 0.55 else 0)
    fy = 7 + (1 if math.sin(t + 0.6) < -0.6 else 0)
    flor = {(fx + 1, fy - 1): VERM_L, (fx, fy): VERM_L, (fx + 2, fy): VERM,
            (fx + 1, fy + 1): VERM_S, (fx + 1, fy): OURO_L}
    if int(q) % 4 == 1:
        flor[(fx + 1, fy - 1)] = BRANCO
    camada(g, flor, FOLHA_C)
    put(g, fx + 3, fy, VERDE)   # peciolo que prende a flor no caule
