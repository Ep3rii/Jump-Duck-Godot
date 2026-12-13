"""6. portal_escadaria (fim da sala do trono): arco de pedra com escada em caracol, tocha."""
from itertools import product

from portais_partes.camada import Cam
from portais_partes.chama import chama, tocha_parede
from portais_partes.cores import NOITE, NOITE_L, PEDRA, PRETO
from portais_partes.detalhes import aduelas, chao_pedra, rejunte_do_anel, tijolos
from portais_partes.mascaras import arco
from portais_partes.medidas import N, onda
from portais_partes.quadro import put, vazio

# quanto mais alto, mais escuro (tom 0 = mais claro): (topo, face) de cada tom
TONS_TOCHA_FORTE = [("c0cbdc", "8b9bb4"), ("8b9bb4", "5a6988"), ("5a6988", NOITE_L), (NOITE_L, NOITE)]
TONS_TOCHA_FRACA = [("8b9bb4", "8b9bb4"), ("8b9bb4", "5a6988"), ("5a6988", NOITE_L), (NOITE_L, NOITE)]
# (y, x0, x1, tom) de cada degrau em volta da coluna
DEGRAUS = [(55, 19, 37, 0), (51, 19, 31, 1), (47, 19, 28, 1), (43, 19, 25, 2), (39, 37, 44, 2),
           (35, 35, 44, 1), (31, 27, 44, 1), (27, 19, 35, 2), (23, 19, 28, 3), (19, 37, 44, 3)]


def _arco_de_pedra(q):
    fora = arco(9, 54, 6, 63, 22)
    vao = arco(19, 44, 16, 63, 13)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=9, oy=6, sombra_x=48)
    anel = arco(15, 48, 12, 63, 17) - vao
    anel = {(x, y) for (x, y) in anel if y < 33}
    aduelas(q, anel, 31.5, 29.5, n=9)
    rejunte_do_anel(q, anel, vao, 33)
    return vao


def _coluna_do_meio(q, vao):
    for y, x in product(range(16, 60), range(30, 34)):
        if (x, y) in vao:
            put(q, x, y, "5a6988" if x == 30 else (NOITE_L if x < 33 else NOITE))


def _sombra_da_ponta(q, x, y, alto, cor):
    for yy in range(y + 1, y + alto + 1):
        put(q, x, yy, cor)


def _degrau(q, vao, tons, y, x0, x1, tom):
    """Degrau em cunha: os da frente cobrem a coluna, os de tras somem atras dela."""
    topo, face = tons[tom]
    junto_coluna = x1 if x0 <= 19 else x0      # a ponta estreita do degrau (cunha)
    larg = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        longe = abs(x - junto_coluna) / larg   # 0 junto da coluna, 1 na parede
        alto = 1 + round(2.4 * longe)          # espelho mais alto na parede: degrau em cunha
        cols = [(y, topo)] + [(y + i, face) for i in range(1, alto + 1)] + [(y + alto + 1, PRETO)]
        for yy, cor in [(yy, cor) for yy, cor in cols if (x, yy) in vao]:
            put(q, x, yy, cor)
        if abs(x - junto_coluna) <= 1:         # a ponta junto da coluna fica na sombra
            _sombra_da_ponta(q, x, y, alto, tons[min(3, tom + 1)][1])


def _escada_em_caracol(q, vao, forte):
    """La dentro: escada em caracol em volta de uma coluna, subindo e sumindo no escuro."""
    for (x, y) in vao:
        put(q, x, y, PRETO)
    _coluna_do_meio(q, vao)
    tons = TONS_TOCHA_FORTE if forte else TONS_TOCHA_FRACA   # tocha baixa: perto escurece
    for (y, x0, x1, tom) in DEGRAUS:
        _degrau(q, vao, tons, y, x0, x1, tom)
    for y, x in product(range(57, 64), range(19, 45)):   # primeiro degrau inteiro, na entrada
        cor = tons[0][0] if y == 57 else ("8b9bb4" if y < 60 else "5a6988")
        put(q, x, y, cor)


def portal_escadaria(f, chama_da_tocha=chama):
    """chama_da_tocha: a chama da tocha (o revisao_04 passa a dele, com um ritmo a mais)."""
    t = f / N
    q = vazio()
    vao = _arco_de_pedra(q)
    tremor = onda(t, 0.0, 2) + 0.5 * onda(t, 0.3, 3)
    forte = tremor > -0.3
    _escada_em_caracol(q, vao, forte)
    if forte:                                      # brilho da tocha na parede de dentro (direita)
        for y in [y for y in range(30, 50, 2) if (44, y) in vao]:
            put(q, 44, y, NOITE_L)
    chao_pedra(q, 4, 59)
    tocha_parede(q, 53, 30, t, 0.2, chama_da_tocha)
    return q
