"""Janela de pedra com o vidro quebrado, ceu escuro e um farrapo de cortina ao vento."""
import math
from itertools import product

from revisao_34_torre_decor_partes.cores import (
    AZUL_ESC, CONT_P, FER, FER_BRILHO, FER_ESC, FER_LUZ, FER_PRETO, MAD_ESC, N, ROXO, TAU,
    VERM_ESC)
from revisao_34_torre_decor_partes.grade import G

VAO_X0, VAO_X1, VAO_Y0, VAO_Y1 = 6, 17, 6, 25
ESTRELAS = ((15, 11, 0), (15, 18, 6), (13, 15, 11))   # x, y, atraso da piscada
# cacos presos no caixilho: "v" vidro, "r" reflexo, "b" beira que brilha, "." buraco
VIDRO = [
    "vvvvvvvvrvvb",
    "vvvvvvvrvvbr",
    "vbbvvvbbvbrv",
    "b..bvb..b.bv",
    "....b.....bv",
    "...........b",
    "...........b",
    "............",
    "............",
    "............",
    "............",
    "............",
    "...........b",
    "b..........b",
    "b.........bv",
    "vb.........b",
    "vrb.......bv",
    "rvvb..b..bvr",
    "vvvrbbvbbvrv",
    "vvrvvvvvvrvv"]
CORTINA_LUZ, CORTINA, CORTINA_SOMBRA = VERM_ESC, ROXO, MAD_ESC
CORTINA_LINHAS = 19
FRANJA = (0, 2, 1, 4, 0)     # quanto falta embaixo em cada coluna do farrapo
RASGO = ((11, 3), (12, 3))   # (linha, coluna) do furo no pano


def _pedra_da_janela(g):
    """Moldura reta de blocos com verga no alto (a outra janela da torre e em arco)."""
    for y, x in product(range(1, 27), range(2, 22)):
        junta = y in (5, 11, 17, 22) and (x < VAO_X0 or x > VAO_X1) or (y < 5 and x in (8, 15))
        g.put(x, y, FER if junta else FER_LUZ)
    g.rect(2, 1, 21, 1, FER_BRILHO)
    g.rect(2, 2, 2, 26, FER_BRILHO)
    g.rect(21, 2, 21, 26, FER)
    g.rect(VAO_X0 - 1, VAO_Y0 - 1, VAO_X1 + 1, VAO_Y1 + 1, FER_ESC)
    g.rect(1, 27, 22, 27, FER_BRILHO)
    g.rect(1, 28, 22, 29, FER_LUZ)
    g.rect(2, 30, 21, 30, FER)
    for x, y in ((20, 1), (21, 1), (21, 2), (2, 12), (22, 29)):   # quinas lascadas
        g.put(x, y, None)
    g.linha(18, 28, 16, 30, FER_ESC)                              # rachadura do peitoril


def _ceu_e_vidro(g, quadro):
    for y, x in product(range(VAO_Y0, VAO_Y1 + 1), range(VAO_X0, VAO_X1 + 1)):
        g.put(x, y, FER_PRETO if y < 13 or (y < 15 and (x + y) % 2) else AZUL_ESC)
    for x, y, atraso in ESTRELAS:
        momento = (quadro + atraso) % N
        if momento < 10:
            g.put(x, y, FER_BRILHO if momento < 5 else FER)
    g.mapa(VAO_X0, VAO_Y0, VIDRO, {"v": FER_ESC, "r": FER, "b": FER_LUZ})


def _linha_do_pano(g, linha, fase):
    """Uma linha do farrapo: o vento empurra mais quanto mais longe do varao."""
    solto = linha / (CORTINA_LINHAS - 1)
    onda = linha * 0.42 - fase
    x0 = int(round(VAO_X0 - 1 + 4.0 * solto ** 1.4 + 2.6 * solto * math.sin(onda)))
    dobra = int(round(1.5 + 1.5 * math.sin(onda + 1.2)))
    for coluna, falta in enumerate(FRANJA):
        if linha >= CORTINA_LINHAS - falta or (linha, coluna) in RASGO:
            continue
        cor = CORTINA_LUZ if coluna == dobra else CORTINA
        g.put(x0 + coluna, VAO_Y0 + linha, CORTINA_SOMBRA if coluna == len(FRANJA) - 1 else cor)


def janela_quebrada(quadro):
    g = G(24, 32)
    _pedra_da_janela(g)
    _ceu_e_vidro(g, quadro)
    for linha in range(CORTINA_LINHAS):
        _linha_do_pano(g, linha, TAU * quadro / N)
    return g.contorna(CONT_P)
