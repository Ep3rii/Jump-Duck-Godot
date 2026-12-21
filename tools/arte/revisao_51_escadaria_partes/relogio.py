"""Rodas dentadas da casa do relogio: 16 quadros que cobrem 60 graus (seis raios e doze dentes: o
laco fecha sem salto). O jogo escolhe o quadro pelo angulo da roda (roda_relogio.gd)."""
import itertools
import math

from revisao_47_palafitas_partes.tinta import contorna, folha, ponto, tira

CONTORNO, ESCURO, MEDIO, CLARO = "3e2731", "733e39", "b86f50", "e4a672"
QUADROS, RAIOS, DENTES = 16, 6, 12
VOLTA_DA_TIRA = math.tau / RAIOS


def _tinta_da_roda(dist, angulo, raio):
    """Cor do pixel a 'dist' do centro e a 'angulo' da roda, ou None no vazado."""
    no_dente = (angulo * DENTES / math.tau) % 1.0 < 0.5
    if dist > raio or (dist > raio - 5 and not no_dente):
        return None
    if dist > raio - 7:
        return CLARO
    if dist > raio - 12:
        return MEDIO
    if dist < 9:
        return ESCURO if dist < 4 else CLARO
    desvio = (angulo + VOLTA_DA_TIRA / 2) % VOLTA_DA_TIRA - VOLTA_DA_TIRA / 2
    lado = abs(math.sin(desvio) * dist)
    if lado < 1.2:
        return MEDIO
    return ESCURO if lado < 2.6 else None


def _quadro(lado, quadro):
    img = folha(lado, lado)
    centro = (lado - 1) / 2
    giro = quadro * VOLTA_DA_TIRA / QUADROS
    for x, y in itertools.product(range(lado), range(lado)):
        dx, dy = x - centro, y - centro
        tinta = _tinta_da_roda(math.hypot(dx, dy), math.atan2(dy, dx) - giro, lado / 2 - 2)
        if tinta:
            ponto(img, x, y, tinta)
    return contorna(img, CONTORNO)


def roda(lado):
    return tira([_quadro(lado, q) for q in range(QUADROS)])
