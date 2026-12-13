"""mangue_base: o tronco se abrindo em raizes-escora que entram na agua (linha AGUA), com a
nata e as marolas mexendo."""
from itertools import product

from revisao_22_brejo_mangue_partes.cores import (AFOGA, AGUA, CASCA, CONT, LUZ, LW, M0, M1, NATA,
                                                  SOMBRA, c)
from revisao_22_brejo_mangue_partes.formas import silhueta_raiz, sombreia
from revisao_22_brejo_mangue_partes.grade import grade
from revisao_22_brejo_mangue_partes.tronco import RAIZ_AEREA_D, RAIZ_AEREA_E, pinta_raiz_aerea

RAIZES_BASE = [
    # (p0, p1, p2, r0, r1): do tronco ate a agua
    ((12, 1), (4, 6), (2, 31), 2.8, 1.4),
    ((18, 2), (12, 12), (11, 31), 2.4, 1.5),
    ((24, 2), (27, 14), (22, 31), 2.4, 1.5),
    ((30, 2), (36, 12), (33, 31), 2.4, 1.5),
    ((36, 1), (44, 6), (45, 31), 2.8, 1.4),
]
GOTA = c("5a6988")


def _raizes_escora(g, w, h):
    # sombra do emaranhado no miolo, abaixo do tronco (le como coisa solida)
    for y, x in product(range(4, h), range(M0 + 2, M1 - 1)):
        g[y][x] = CONT
    mask = set()
    # tronco descendo da peca de cima (linhas 0..6 com o miolo inteiro)
    for y, x in product(range(0, 3), range(M0 + 1, M1)):
        mask.add((x, y))
    for p0, p1, p2, r0, r1 in RAIZES_BASE:
        silhueta_raiz(mask, p0, p1, p2, r0, r1)
    sombreia(g, mask, w, h, salt=3)
    # as beiradas do tronco nas linhas de cima seguem o contorno do mangue_tronco
    for y in range(0, 2):
        g[y][M0] = CONT
        g[y][M1] = CONT
        g[y][M0 + 1] = LUZ
    return mask


def _raizes_aereas(g, mask):
    """As raizes aereas do tronco descem ate encontrar a raiz-escora de fora (sem ponta solta)."""
    for xr in (RAIZ_AEREA_E, RAIZ_AEREA_D):
        _raiz_aerea_ate_a_escora(g, mask, xr)


def _raiz_aerea_ate_a_escora(g, mask, xr):
    for y in range(0, AGUA):
        if (xr, y) in mask:
            return
        pinta_raiz_aerea(g, xr, y, CASCA if y % 5 else SOMBRA)


def _afoga(g, w, h):
    for y, x in product(range(AGUA, h), range(w)):
        if g[y][x] is not None:
            g[y][x] = AFOGA.get(g[y][x], g[y][x])


def _marola(g, f, w, lado, fase):
    borda = 1 if lado < 0 else w - 2
    k = (f + fase) % 16
    x = borda - (k // 6) if lado < 0 else borda + (k // 6)  # anda para fora
    if 0 <= x < w and g[AGUA][x] is None:
        g[AGUA][x] = NATA
    if k < 6 and 0 <= x + lado < w and g[AGUA][x + lado] is None:
        g[AGUA][x + lado] = NATA


def _nata_e_marolas(g, f, w):
    """Nata batendo nas raizes (anda 1 px/quadro) e marolas saindo para os dois lados."""
    for x in range(w):
        if g[AGUA][x] is not None and (x - f) % 16 in (0, 1, 2, 7, 8):
            g[AGUA][x] = NATA
    for lado, fase in product((-1, 1), (0, 8)):
        _marola(g, f, w, lado, fase)


def base(f):
    w, h = LW, 32
    g = grade(w, h)
    mask = _raizes_escora(g, w, h)
    _raizes_aereas(g, mask)
    _afoga(g, w, h)
    _nata_e_marolas(g, f, w)
    # gotinha caindo da raiz da esquerda (fase propria)
    k = f % 16
    y = 10 + k
    if k < 8 and y < AGUA and g[y][4] is None:
        g[y][4] = GOTA
    return g
