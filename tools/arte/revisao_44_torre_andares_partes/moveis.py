"""Decoracoes de chao paradas: os vasos (inteiro e quebrado) e a mesa com o mapa."""
from revisao_34_torre_decor_partes.cores import (
    AZUL_ESC, CONT, CREME, FER, FER_BRILHO, FER_ESC, FER_LUZ, MAD, MAD_CLARA, MAD_ESC, MAD_LUZ,
    MAD_MEIO, VERDE_ESC, VERM)
from revisao_34_torre_decor_partes.grade import G

CORES_VASO = {"l": MAD_CLARA, "L": MAD_MEIO, "m": MAD_LUZ, "d": MAD, "e": MAD_ESC, "g": MAD_MEIO,
              "h": MAD_CLARA, "f": AZUL_ESC, "F": FER_LUZ}
VASO_INTEIRO = [
    "................",
    "....h......g....",
    "...hgh...ghg....",
    "....g.g...g.....",
    ".h..gg...gg.gh..",
    ".gg..g..gg.gg...",
    "...gggg.g.gg....",
    "......ggggg.....",
    ".......gg.......",
    "...LlLLLLmmmd...",
    "...mmmmmmmddd...",
    "....LLmmmmdd....",
    "...LlLmmmmmdd...",
    "..LlLmmmmmmddd..",
    "..FfFfFfFfFfFf..",
    "..LLmmmmmmmddd..",
    "...Lmmmmmmddd...",
    "....mmmmmddd....",
    "....mmmmdddd....",
    "................"]
VASO_QUEBRADO = ["................"] * 7 + [
    "..LL............",
    "..LlL...........",
    "..mmmd..........",
    "...Lmee.........",
    "..LlmeeeL.......",
    ".LlLmmeemd......",
    ".LlmmmmmmdL.....",
    ".FfFfFfFfFf.....",
    ".LLmmmmmmdd...h.",
    "..LmmmmmddeggLm.",
    "...mmmmddeegLmd.",
    "...mmmdddeeeLmd.",
    "................"]
MESA_W, MESA_H = 40, 24
ROTA = ((9, 16), (11, 15), (13, 16), (15, 17), (17, 16))
X_DO_DESTINO = ((20, 14), (22, 14), (21, 15), (20, 16), (22, 16))
COSTA_DO_MAPA = ((10, 10), (11, 9), (12, 10), (13, 11), (18, 10), (19, 10), (20, 11))


def _vaso(desenho):
    g = G(16, 20)
    g.mapa(0, 0, desenho, CORES_VASO)
    return g.contorna(CONT)


def vasos():
    return [_vaso(VASO_INTEIRO), _vaso(VASO_QUEBRADO)]


def _tampo_e_pernas(g):
    g.rect(1, 9, 38, 12, MAD_LUZ)                     # tampo visto um pouco de cima
    g.rect(1, 9, 38, 9, MAD_MEIO)
    g.rect(1, 13, 38, 14, MAD)
    g.rect(3, 15, 36, 15, MAD_ESC)
    for x in (4, 32):
        g.rect(x, 15, x + 3, 22, MAD)
        g.rect(x, 15, x, 22, MAD_LUZ)
        g.rect(x + 3, 15, x + 3, 22, MAD_ESC)
    g.rect(8, 19, 31, 20, MAD)                        # travessa entre as pernas
    g.rect(8, 19, 31, 19, MAD_LUZ)


def _mapa_aberto(g):
    """O pergaminho cobre o tampo e cai pela frente da mesa, onde da para ler a rota."""
    g.rect(7, 8, 25, 18, CREME)
    g.rect(7, 13, 25, 13, MAD_CLARA)                  # a dobra na quina do tampo
    g.rect(6, 7, 7, 10, MAD_CLARA)                    # pontas enroladas
    g.rect(25, 7, 26, 10, MAD_CLARA)
    g.rect(8, 18, 24, 18, MAD_CLARA)
    for x, y in ROTA:
        g.put(x, y, MAD)
    for x, y in X_DO_DESTINO:
        g.put(x, y, VERM)
    for x, y in COSTA_DO_MAPA:
        g.put(x, y, MAD_MEIO)
    g.rect(15, 10, 16, 11, VERDE_ESC)


def _castical_apagado(g):
    g.rect(30, 10, 35, 10, FER)
    g.rect(31, 9, 34, 9, FER_LUZ)
    g.rect(32, 7, 33, 8, FER)
    g.rect(31, 6, 34, 6, FER_BRILHO)
    g.rect(32, 2, 33, 5, CREME)
    g.rect(33, 3, 33, 5, MAD_CLARA)
    g.put(32, 1, FER_ESC)


def mesa_mapa():
    g = G(MESA_W, MESA_H)
    _tampo_e_pernas(g)
    _mapa_aberto(g)
    _castical_apagado(g)
    return g.contorna(CONT)
