"""Raposa (23x17): trote com os mapas aprovados do inimigos.py e a derrota (achata, quica, gira,
de costas, some)."""
import math

from inimigos_partes.desenho_16 import mapa
from inimigos_partes.raposa import R_CAUDA, R_CORPO
from pixelkit.canvas import Canvas
from revisao_02_inimigos_partes.cores import BRANCO, ESC, LARANJA, LARANJA_S, MARROM, PRETO
from revisao_02_inimigos_partes.grade import borda_escura, desloca, dissolve, escala_y

R_W, R_H = 23, 17
R_LEG = {"o": MARROM, "O": LARANJA, "s": LARANJA_S, "w": BRANCO, "k": PRETO}
# Raposa de barriga para cima (linhas 10..16 do quadro, a mesma altura de corpo do trote):
# tronco deitado com a barriga clara em cima, cabeca de ponta-cabeca (queixo branco em cima,
# orelhas para baixo) com o olho em X; as pernas curtas (2 px) sao pintadas por cima, esperneando.
R_COSTAS = [
    "..............ooooooo..",
    "...ooooooooooowwwwwwOo.",
    "..oOOOOOOOOOOoOOOOOOOOk",
    "..oOOOOOOOOOOoOOOOkOOo.",
    "..oOOOOOOOOOOoOOOOOOo..",
    "..ossssssssssooOOoOOo..",
    "...ooooooooooo.oo.oo...",
]  # linhas 10..16
R_CAUDA_V = list(reversed(R_CAUDA))  # cauda de cabeca para baixo (ponta branca embaixo)
assert all(len(_ln) == R_W for _ln in R_COSTAS), R_COSTAS
PES_Y = 16.5  # linha dos pes: o achatamento da derrota e em volta dela
OLHO_X = ((17, -1), (18, 0), (19, -1), (17, 1), (19, 1))  # (x, dy) em volta da linha do olho


def _perna(cv, hx, hy, fx, fy, perto):
    """Perna de 2 px do quadril (hx, hy) ate o pe (fx, fy), com o pe escuro."""
    n = max(1, fy - hy)
    for s in range(n + 1):
        x = int(round(hx + (fx - hx) * s / float(n)))
        y = hy + s
        cor = ESC if s == n else (MARROM if perto else ESC)
        cv.set(x, y, cor)
        cv.set(x + 1, y, ESC if not perto or s == n else MARROM)


def _levanta(f):
    """Quantos px o pe sobe na fase f do passo."""
    if math.sin(f) < -0.75:
        return 2
    return 1 if math.sin(f) < -0.2 else 0


def raposa_trote(i, pernas=None, olho=None):
    cv = Canvas(R_W, R_H)
    fase = 2 * math.pi * i / 16.0
    bob = 1 if math.sin(2 * fase + 0.6) > 0.55 else 0        # o corpo afunda 1 px no apoio
    rabo = int(round(1.4 * math.sin(fase - 0.9)))             # cauda: 3 alturas
    # quatro pernas, trote em diagonal (perto-tras com longe-frente)
    sets = pernas if pernas is not None else [
        (6, fase + math.pi, True), (14, fase, True), (10, fase + 0.35, False), (18, fase + math.pi + 0.35, False)]
    for hx, f, perto in sorted(sets, key=lambda s: s[2]):     # as de longe primeiro
        _perna(cv, hx, 13 + bob, int(round(hx + 2.0 * math.cos(f))), 16 - _levanta(f), perto)
    mapa(cv, R_CAUDA, R_LEG, 0, 6 + bob - rabo)
    mapa(cv, R_CORPO, R_LEG, 0, 1 + bob)
    if i in (5, 6, 7):  # orelha de tras mexe de vez em quando
        cv.set(15, 1 + bob, None)
        cv.set(15, 2 + bob, MARROM)
    if olho == "x":
        for a, dy in OLHO_X:
            cv.set(a, 5 + bob + dy, PRETO)
    borda_escura(cv, MARROM, ESC)
    return cv


def _perna_de_costas(cv, i, j, hx, perto, oy):
    f = 2 * math.pi * i / 7.0 + j * 1.9
    comp = 3 if math.sin(f) > 0.2 else 2           # perna esticada (3) ou dobrada (2)
    dx = int(round(math.cos(f)))
    for s_ in range(comp):
        y = 10 + oy - s_
        x = hx + (dx if s_ == comp - 1 else 0)
        pata = s_ == comp - 1
        cor = ESC if (pata or not perto) else MARROM
        cv.set(x, y, cor)
        cv.set(x + 1, y, cor)


def raposa_costas(i, oy=0, rabo=0):
    """Barriga para cima, esperneando: cada quadro i tem as 4 pernas num ponto diferente do
    chute (pata sobe/desce 1 px e vai para tras/frente) e a cauda abana fraquinho. As pernas de
    longe primeiro (quase-preto do contorno), as de perto em marrom com a pata escura."""
    cv = Canvas(R_W, R_H)
    mapa(cv, R_CAUDA_V, R_LEG, 0, 7 + oy + rabo)
    mapa(cv, R_COSTAS, R_LEG, 0, 10 + oy)
    borda_escura(cv, MARROM, ESC)
    for j, (hx, perto) in sorted(enumerate(((5, False), (3, True), (11, False), (9, True))),
                                 key=lambda t: t[1][1]):
        _perna_de_costas(cv, i, j, hx, perto, oy)
    return cv


def _quadro_da_derrota(i):
    cores = (ESC, MARROM)
    if i <= 2:                      # achata e volta
        return escala_y(raposa_trote(3, olho="x"), (0.62, 0.46, 0.8)[i], PES_Y, cores, ESC)
    if i <= 4:                      # quica: no ar (sobe 1 px e encolhe as pernas ate 2 px)
        pern = [(6, -1.5 - 0.3 * i, True), (14, -1.6 + 0.2 * i, True), (10, -1.4, False),
                (18, -1.7 + 0.3 * i, False)]
        return desloca(raposa_trote(3 + i, pernas=pern, olho="x"), 0, -1)
    if i == 5:                      # girando: de lado, achatada pelo giro, ainda no ar
        return desloca(escala_y(raposa_trote(9, olho="x"), 0.5, PES_Y, cores, ESC), 0, -2)
    if i == 6:                      # perfil fino (de quina)
        return desloca(escala_y(raposa_costas(2), 0.34, PES_Y, cores, ESC), 0, -1)
    if i == 7:                      # meio virada: aparece a barriga
        return escala_y(raposa_costas(4), 0.68, PES_Y, cores, ESC)
    if i == 8:                      # cai de costas e amassa um pouco
        return escala_y(raposa_costas(5), 0.86, PES_Y, cores, ESC)
    # esperneia; a cauda abana e o corpo treme 1 px
    return raposa_costas(i, oy=-1 if i in (10, 13) else 0, rabo=(0, -1, 0, 1)[i % 4])


def raposa_derrota(i):
    """Pisao: achata (2 quadros), quica no ar encolhendo as pernas, gira de lado (perfil fino,
    depois meio virada mostrando a barriga), cai de barriga para cima, esperneia e some."""
    cv = _quadro_da_derrota(i)
    if i >= 11:
        cv = dissolve(cv, (i - 10) / 6.0, i)
    return cv
