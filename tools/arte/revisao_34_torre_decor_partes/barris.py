"""Barril em pe (2 variantes) e a pilha de tres barris deitados com calcos."""
import math
from itertools import product

from revisao_34_torre_decor_partes.cores import (
    CONT, FER, FER_ESC, FER_LUZ, FER_PRETO, MAD, MAD_ESC, MAD_LUZ, MAD_MEIO, OURO, OURO_ESC)
from revisao_34_torre_decor_partes.grade import G


def _linha_aduelas(g, y, xa, xb):
    for x in range(xa, xb + 1):
        u = (x - xa + 0.5) / float(xb - xa + 1)
        cor = MAD_MEIO if 0.18 < u < 0.38 else (MAD if u > 0.68 else MAD_LUZ)
        if u > 0.9:
            cor = MAD_ESC
        g.put(x, y, cor)


def _linha_aro(g, x0, w, ya, y):
    linha = [x for x in range(g.w) if g.get(x, y) is not None and x0 <= x < x0 + w]
    if not linha:
        return
    a, b = min(linha), max(linha)
    for x in range(a, b + 1):
        u = (x - a) / float(max(1, b - a))
        cor = FER_LUZ if u < 0.3 else (FER if u < 0.75 else FER_ESC)
        g.put(x, y, FER_PRETO if y == ya + 1 and u > 0.75 else cor)


def _corpo_barril(g, x0, y0, w, h):
    """Barril em pe ocupando [x0, x0+w) x [y0, y0+h)."""
    cx = x0 + w / 2.0
    for y in range(y0 + 2, y0 + h):
        t = (y - y0 - 1) / float(h - 2)
        hw = w / 2.0 - 1.4 + 1.4 * math.sin(math.pi * t)
        _linha_aduelas(g, y, int(round(cx - hw)), int(round(cx + hw)) - 1)
    for x, y in product((x0 + 4, x0 + w - 5), range(y0 + 3, y0 + h - 1)):   # juntas das aduelas
        if g.get(x, y) in (MAD_LUZ, MAD_MEIO):
            g.put(x, y, MAD)
    for ya, y in ((ya, y) for ya in (y0 + 4, y0 + h - 4) for y in (ya, ya + 1)):   # aros de ferro
        _linha_aro(g, x0, w, ya, y)
    # tampa vista de cima: borda e o fundo escuro
    g.rect(int(cx - w / 2.0 + 2), y0 + 1, int(cx + w / 2.0 - 3), y0 + 1, MAD_LUZ)
    g.rect(int(cx - w / 2.0 + 1), y0 + 2, int(cx + w / 2.0 - 2), y0 + 2, MAD)
    g.rect(int(cx - w / 2.0 + 3), y0 + 2, int(cx + w / 2.0 - 4), y0 + 2, MAD_ESC)


def barril(var):
    g = G(16, 18)
    _corpo_barril(g, 1, 0, 14, 17)
    if var == 1:  # coroa do Rei pintada no meio
        g.mapa(5, 8, ["o.o.o", "ooooo", "OOOOO"], {"o": OURO, "O": OURO_ESC})
    return g.contorna(CONT)


def _cor_fundo(x, y, cx, cy, r):
    """Cor do fundo redondo do barril deitado em (x, y); None fora do circulo."""
    dx, dy = x + 0.5 - cx, y + 0.5 - cy
    d = math.hypot(dx, dy)
    if d > r:
        return None
    if d > r - 1.5:                       # aro de ferro (luz em cima a esquerda)
        k = dx + dy
        return FER_LUZ if k < -r * 0.5 else (FER if k < r * 0.55 else FER_ESC)
    banda = int((y - (cy - r)) // 3)      # tabuas deitadas
    cor = MAD_MEIO if banda % 2 else MAD_LUZ
    if int(y - (cy - r)) % 3 == 0:
        cor = MAD
    if dx + dy > r * 0.55:
        cor = MAD if cor != MAD else MAD_ESC
    return cor


def _fundo_barril(g, cx, cy, r):
    linhas = range(int(cy - r) - 1, int(cy + r) + 2)
    colunas = range(int(cx - r) - 1, int(cx + r) + 2)
    for y, x in product(linhas, colunas):
        cor = _cor_fundo(x, y, cx, cy, r)
        if cor is not None:
            g.put(x, y, cor)
    g.put(int(cx), int(cy), MAD_ESC)             # batoque
    g.put(int(cx) - 1, int(cy), MAD_ESC)


def barris_pilha():
    g = G(40, 32)
    _fundo_barril(g, 19.5, 9.0, 7.5)
    _fundo_barril(g, 10.5, 23.0, 7.5)
    _fundo_barril(g, 29.5, 23.0, 7.5)
    for xs in ((1, 2, 3), (36, 37, 38)):          # calcos de madeira
        for k, x in enumerate(xs):
            alto = k + 1 if xs[0] == 1 else 3 - k
            g.rect(x, 31 - alto, x, 30, MAD)
            g.put(x, 31 - alto, MAD_LUZ)
    return g.contorna(CONT)
