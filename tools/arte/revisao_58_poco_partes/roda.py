"""Roda d'agua: 16 quadros que cobrem 60 graus (seis raios, doze pas), como a roda do relogio."""
import itertools
import math

from revisao_47_palafitas_partes.tinta import contorna, folha, ponto, tira

CONTORNO, ESCURO, MEDIO, CLARO = "3e2731", "733e39", "b86f50", "e4a672"
AGUA, AGUA_CLARA = "0099db", "2ce8f5"
QUADROS, RAIOS, PAS = 16, 6, 12
VOLTA_DA_TIRA = math.tau / RAIOS
LARGURA_DO_ARO = 5


def _na_pa(dist, angulo, raio):
    """As pas saem do aro para fora, inclinadas."""
    fase = (angulo * PAS / math.tau + (raio - dist) * 0.02) % 1.0
    return fase * math.tau / PAS * dist


def _tinta(dist, angulo, raio):
    if dist > raio:
        return None
    if dist > raio - 9:
        desvio = _na_pa(dist, angulo, raio)
        if desvio < 3:
            return CLARO if desvio < 1 else MEDIO
        return (AGUA_CLARA if desvio < 5 else AGUA) if desvio < 7 and dist < raio - 4 else None
    if dist > raio - 9 - LARGURA_DO_ARO:
        return MEDIO if dist > raio - 12 else ESCURO
    if dist < 8:
        return ESCURO if dist < 4 else CLARO
    desvio = (angulo + VOLTA_DA_TIRA / 2) % VOLTA_DA_TIRA - VOLTA_DA_TIRA / 2
    lado = abs(math.sin(desvio) * dist)
    return CLARO if lado < 1.2 else MEDIO if lado < 2.6 else None


def _quadro(lado, quadro):
    img = folha(lado, lado)
    centro = (lado - 1) / 2
    giro = quadro * VOLTA_DA_TIRA / QUADROS
    for x, y in itertools.product(range(lado), range(lado)):
        dx, dy = x - centro, y - centro
        tinta = _tinta(math.hypot(dx, dy), math.atan2(dy, dx) - giro, lado / 2 - 2)
        if tinta:
            ponto(img, x, y, tinta)
    return contorna(img, CONTORNO)


def roda_dagua():
    return tira([_quadro(128, q) for q in range(QUADROS)])
