"""9. portal_topo (fim do poco): escada final para o arco de luz dourada (raios pulsando).
As partes publicas (raios, arco, luz, escada) tambem servem a versao do revisao_04."""
import math
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import PEDRA, PRETO
from portais_partes.detalhes import aduelas, chao_pedra, rejunte_do_anel, tijolos
from portais_partes.mascaras import arco
from portais_partes.medidas import H, N, VIZINHOS_4, W, onda
from portais_partes.quadro import put, vazio

CENTRO_DOS_RAIOS = (31.5, 26)
BRILHINHOS = ((7, 20), (56, 18), (4, 40), (59, 42), (14, 4), (49, 5))


def _raio(q, i, ang, comp):
    cx, cy = CENTRO_DOS_RAIOS
    for d in range(20, comp):
        x = round(cx + math.cos(ang) * d)
        y = round(cy + math.sin(ang) * d * 0.85)
        if not (0 <= x < W and 0 <= y < H) or ((d + i) % 2 and d > comp - 8):
            continue
        put(q, x, y, "fee761" if d < comp - 5 else "feae34")


def raios_de_luz(q, t, desvio_de_fase=0.0):
    """Raios saindo de tras do arco (pulsando, um sim um nao fora de fase; desvio_de_fase
    afasta a fase de cada raio, como no revisao_04)."""
    for i in range(13):
        ang = math.pi + (i + 0.5) * math.pi / 13
        fase = (0.0 if i % 2 else 0.5) + i * desvio_de_fase
        _raio(q, i, ang, 33 + round(4 * onda(t, fase)))


def arco_dourado(q):
    """Arco de pedra com aduelas de ouro; devolve o vao."""
    fora = arco(10, 53, 7, 63, 21)
    vao = arco(19, 44, 16, 63, 13)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=10, oy=7, sombra_x=47)
    anel = arco(16, 47, 13, 63, 16) - vao
    anel = {(x, y) for (x, y) in anel if y < 32}
    aduelas(q, anel, 31.5, 29.5, n=9, cores=("fee761", "feae34", "f77622"), rejunte="be4a2f")
    rejunte_do_anel(q, anel, vao, 32)
    return vao


def _cor_da_luz(x, y, raio):
    d = math.hypot((x + 0.5 - 32) * 1.0, (y - 27) * 0.8)
    if d < raio:
        return "ffffff"
    if d < raio + 4:
        return "fee761" if (d < raio + 2 or (x + y) % 2) else "feae34"
    if d < raio + 9:
        return "feae34" if (d < raio + 7 or (x + y) % 2) else "f77622"
    return "f77622"


def luz_dourada(q, vao, pulso):
    """A luz la dentro: branco no meio, ouro em volta (o miolo cresce e encolhe com o pulso)."""
    raio = 7.5 + 1.5 * pulso
    for (x, y) in vao:
        put(q, x, y, _cor_da_luz(x, y, raio))


def _cor_do_degrau(k, linha, d, meia):
    if d > meia - 1:
        return "5a6988" if k < 3 else "8b9bb4"
    if linha == 0:
        return "ffffff" if k >= 3 else "c0cbdc"
    if linha == 1:
        return "c0cbdc" if k >= 3 else "8b9bb4"
    return "8b9bb4" if k >= 3 else "5a6988"


def _degrau_de_luz(q, vao, k):
    y = 58 - k * 5
    meia = 12.5 - k * 1.6
    for x, yy in product(range(19, 45), range(y, y + 5)):
        d = abs(x + 0.5 - 32)
        if d <= meia and (x, yy) in vao:
            put(q, x, yy, _cor_do_degrau(k, yy - y, d, meia))


def escada_de_luz(q, vao):
    """Escada de pedra subindo para a luz (degraus mais estreitos e mais claros la em cima)."""
    for k in range(6):
        _degrau_de_luz(q, vao, k)


def _brilhinho(q, x, y, k):
    if k >= 3:
        return
    put(q, x, y, "ffffff")
    if k != 1:
        return
    for ox, oy in VIZINHOS_4:
        put(q, x + ox, y + oy, "fee761")


def portal_topo(f):
    t = f / N
    q = vazio()
    raios_de_luz(q, t)
    vao = arco_dourado(q)
    luz_dourada(q, vao, onda(t))
    escada_de_luz(q, vao)
    for i, (x, y) in enumerate(BRILHINHOS):        # brilhinhos piscando em volta
        _brilhinho(q, x, y, (f + i * 3) % 8)
    chao_pedra(q, 5, 58)
    return q
