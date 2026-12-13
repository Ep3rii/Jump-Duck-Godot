"""1. portal_caminho (fim da fazenda): arco de madeira rustico sobre a estradinha, placa de seta."""
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import CONT, FOLHA_CONT, MAD, MAD_CLARA, PRETO, VERDE
from portais_partes.detalhes import chao_grama
from portais_partes.mascaras import elipse, grossa, poligono, retangulo
from portais_partes.medidas import N, onda
from portais_partes.quadro import hash_pixel, put, vazio

COPAS_LA_DENTRO = ((22, 20, 4), (29, 18, 4), (36, 19, 5), (42, 22, 4), (26, 24, 3), (39, 26, 3))
TUFOS = [(13, 11, 5, 3, 0.0), (22, 10, 4, 2.5, 0.3), (31, 10, 3, 2, 0.55), (43, 10, 5, 3, 0.15),
         (52, 12, 4, 3.5, 0.7), (15, 19, 3, 3.5, 0.4), (49, 18, 3, 4, 0.85), (18, 25, 2, 2.5, 0.6)]
CIPOS = ((11, 15, 9, 0.2), (51, 16, 11, 0.6), (40, 13, 5, 0.9))
FLORES = ((3, "fee761"), (55, "ffffff"), (60, "f6757a"), (25, "ffffff"))


def _mata_la_dentro(q):
    """A estradinha entrando numa mata escura (copas e troncos la no fundo)."""
    cena = retangulo(20, 17, 43, 63)
    Cam(CONT).add(cena, PRETO).pinta(q)
    for (x, y) in cena:
        if y < 29:
            put(q, x, y, "193c3e" if y < 28 or x % 2 else PRETO)
    for cx, cy, r in COPAS_LA_DENTRO:
        for (x, y) in elipse(cx, cy, r, r - 1) & cena:
            put(q, x, y, "265c42" if y < cy - 1 and x < cx + 1 else "193c3e")
    for x, y in product((23, 27, 37, 41), range(26, 44)):   # troncos la no fundo
        put(q, x, y, "193c3e")


def _cor_estrada_longe(x, y, d, meia, frac):
    if d > meia - 1.2:
        return CONT
    if frac < 0.5:
        return "733e39" if frac > 0.15 else CONT
    if frac > 0.6 and hash_pixel(x, y, 4) % 9 == 0:
        return CONT
    return "b86f50" if frac > 0.8 else "733e39"


def _estrada_e_luz(q, t):
    for y, x in product(range(41, 64), range(20, 44)):     # estrada em perspectiva
        frac = (y - 41) / 22.0
        meia = 1 + frac * 8.5
        d = abs(x + 0.5 - 32)
        if d <= meia:
            put(q, x, y, _cor_estrada_longe(x, y, d, meia, frac))
    luz = "fee761" if onda(t) > -0.3 else "feae34"
    put(q, 31, 40, luz)
    put(q, 32, 40, luz)
    put(q, 31, 39, "feae34")
    put(q, 32, 39, "feae34")


def _estrada_no_pe(q):
    """Grama no pe com a estrada passando."""
    chao_grama(q, 0, 63)
    for y, x in product(range(60, 64), range(64)):
        meia = 11 + (y - 60) * 1.4
        d = abs(x + 0.5 - 32)
        if d > meia:
            continue
        cor = "c28569" if y == 60 else ("b86f50" if (x * 3 + y) % 7 else "e4a672")
        put(q, x, y, "733e39" if d > meia - 1 else cor)


def _placa_de_seta(q):
    """Placa de seta apontando para a entrada."""
    pl = Cam(CONT)
    pl.add(retangulo(6, 46, 7, 59), MAD, 1)
    pl.add(poligono([(1, 41), (10, 41), (14, 44.5), (10, 48), (1, 48)]), MAD_CLARA, 2)
    pl.pinta(q)
    for x in range(3, 11):
        put(q, x, 44, "733e39")
    for x, y in ((11, 43), (11, 45), (10, 42), (10, 46)):
        put(q, x, y, "733e39")


def _postes_e_trave(q):
    mad = Cam(CONT)
    mad.add(retangulo(15, 15, 19, 61), MAD, 1)
    mad.add(retangulo(44, 15, 48, 61), MAD, 2)
    mad.add(grossa([(20, 24), (25, 18)], 1), MAD, 3)
    mad.add(grossa([(43, 24), (38, 18)], 1), MAD, 4)
    mad.add(retangulo(9, 12, 54, 16), MAD, 5)
    mad.pinta(q)
    for y in range(17, 61):                      # casca dos postes
        if y % 5 != 0:
            put(q, 17, y, "733e39")
            put(q, 46, y, "733e39")
    for x in range(11, 53, 6):                   # veios da trave
        put(q, x, 14, "733e39")
        put(q, x + 1, 14, "733e39")
    for ex in (9, 54):                           # pontas do tronco (aneis)
        put(q, ex, 13, "e4a672")
        put(q, ex, 14, "c28569")
        put(q, ex, 15, "e4a672")
    put(q, 16, 30, "3e2731")
    put(q, 45, 40, "3e2731")


def _tufo(q, cx, cy, rx, ry, dx):
    """Tufo de folhagem; a metade de cima balanca dx px."""
    m = set()
    for (x, y) in elipse(cx, cy, rx, ry):
        m.add((x + (dx if y <= cy else 0), y))
    Cam(FOLHA_CONT).add(m, VERDE).pinta(q)
    for (x, y) in m:
        if hash_pixel(x - (dx if y <= cy else 0), y, 3) % 9 == 0:
            put(q, x, y, "265c42")


def _folhagem_e_cipos(q, t):
    """Folhagem em cima da trave e descendo pelos postes; cipos com folhinha na ponta."""
    for (cx, cy, rx, ry, fs) in TUFOS:
        _tufo(q, cx, cy, rx, ry, round(onda(t, fs)))
    for (x0, y0, n, fs) in CIPOS:
        for i in range(n):
            dx = round(onda(t, fs) * (i / n))
            put(q, x0 + dx, y0 + i, "3e8948" if i % 3 else "63c74d")
        dx = round(onda(t, fs))
        put(q, x0 + dx - 1, y0 + n, "63c74d")
        put(q, x0 + dx, y0 + n, "3e8948")


def portal_caminho(f):
    t = f / N
    q = vazio()
    _mata_la_dentro(q)
    _estrada_e_luz(q, t)
    _estrada_no_pe(q)
    _placa_de_seta(q)
    _postes_e_trave(q)
    _folhagem_e_cipos(q, t)
    for x, cor in FLORES:                        # florzinhas na grama
        put(q, x, 59, cor)
    return q
