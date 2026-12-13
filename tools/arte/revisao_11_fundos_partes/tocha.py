"""Tocha da parede: cabo e aro fixos, chama com 16 desenhos unicos e uma fagulha subindo."""
import math

from pixelkit.contorno import CONTORNO_PEDRA
from revisao_11_fundos_partes.cores import N, TAU, c
from revisao_11_fundos_partes.grade import V4, V8, Grade

FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ = c("be4a2f"), c("f77622"), c("feae34"), c("fee761")
CONTORNO_PEDRA_C = c(CONTORNO_PEDRA)
BASE_DA_CHAMA = 13
CAMADAS_DA_CHAMA = 4


def _cabo(g):
    cabo = {(x, y) for x in range(6, 10) for y in range(15, 31)}
    for x, y in cabo:
        g.put(x, y, c("b86f50") if x < 8 else c("733e39"))
    for x in range(6, 10):  # amarra de corda no meio do cabo
        g.put(x, 21, c("3e2731") if x == 9 else c("c28569"))
    g.contorno_dentro(cabo, c("3e2731"))


def _linha_da_chama(fogo, y, topo, balanco, p):
    rel = (y - topo) / float(BASE_DA_CHAMA - topo)
    hw = 0.55 + 3.3 * math.sin(min(1.0, rel * 1.3) * math.pi / 2)
    hw += 0.55 * math.sin(TAU * 1.6 * rel + 2 * p) * (1 - rel * 0.6)  # bojos subindo
    meio = 8.0 + balanco * (1 - rel) ** 1.6
    for x in range(2, 14):
        if abs(x + 0.5 - meio) <= hw:
            fogo.add((x, y))


def _lingua(fogo, f, topo, balanco):
    """Lingua solta que se desprende da ponta em metade do laco."""
    fase = (f % 8) / 8.0
    ly = int(round(topo - 1 - 4 * fase))
    lx = int(round(8 + balanco * 0.9 - 0.5))
    if not (f < 8 and ly >= 0 and fase > 0.1):
        return
    fogo.add((lx, ly))
    if fase < 0.6:
        fogo.add((lx, ly + 1))


def _forma_da_chama(f):
    p = TAU * f / N
    topo = 2.0 + 1.3 * math.sin(p) + 0.7 * math.sin(2 * p + 1.1)   # ponta sobe e desce
    balanco = 1.6 * math.sin(p + 0.6) + 0.6 * math.sin(3 * p)        # ponta para os lados
    fogo = set()
    for y in range(0, BASE_DA_CHAMA):
        if y >= topo:
            _linha_da_chama(fogo, y, topo, balanco, p)
    _lingua(fogo, f, topo, balanco)
    return fogo


def _pinta_camadas(g, fogo):
    """Descasca a chama de fora para dentro: borda escura, miolo claro."""
    base = {(x, BASE_DA_CHAMA) for x in range(4, 12)}
    camada = {}
    atual = set(fogo)
    for k in range(CAMADAS_DA_CHAMA):
        viz = atual | base
        borda = {q for q in atual if any((q[0] + dx, q[1] + dy) not in viz for dx, dy in V4)}
        for q in borda:
            camada[q] = k
        atual -= borda
    for q in atual:
        camada[q] = CAMADAS_DA_CHAMA
    cores = (FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ, FOGO_LUZ)
    for (x, y), k in camada.items():
        g.put(x, y, cores[k])


def _fagulha(g, f, fogo):
    """Fagulha que sobe (laco proprio de 16): sai da chama e some no alto."""
    fy = int(round(9 - 10.0 * ((f + 5) % N) / N))
    fx = int(round(8 + 3.2 * math.sin(TAU * ((f + 5) % N) / N * 1.5 + 0.4)))
    if 0 <= fy and all((fx + dx, fy + dy) not in fogo for dx, dy in V8 + ((0, 0),)):
        g.put(fx, fy, FOGO_MEIO if fy > 3 else FOGO)


def _aro(g):
    aro = {(x, y) for x in range(4, 12) for y in range(13, 16)}
    for x, y in aro:
        g.put(x, y, c("5a6988") if y == 14 else c("3a4466"))
    g.contorno_dentro(aro, CONTORNO_PEDRA_C)


def tocha(f):
    """Cabo e aro como antes (16x32); chama desenhada por linha com fases que fecham em 16."""
    g = Grade(16, 32)
    _cabo(g)
    fogo = _forma_da_chama(f)
    _pinta_camadas(g, fogo)
    _fagulha(g, f, fogo)
    _aro(g)
    return g
