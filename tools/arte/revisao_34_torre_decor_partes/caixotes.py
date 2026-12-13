"""Caixotes de fundo empilhados (madeira escura com cantoneiras; nao e a caixa de pegar)."""
from revisao_34_torre_decor_partes.cores import CONT, FER, FER_LUZ, MAD, MAD_ESC, MAD_LUZ, MAD_MEIO
from revisao_34_torre_decor_partes.grade import G


def _caixote(g, x0, y0, w, h, marca):
    g.rect(x0, y0, x0 + w - 1, y0 + h - 1, MAD)
    for y in range(y0 + 1, y0 + h - 1):          # tabuas deitadas
        if (y - y0) % 3 == 0:
            g.rect(x0 + 1, y, x0 + w - 2, y, MAD_ESC)
        elif (y - y0) % 3 == 1:
            g.rect(x0 + 2, y, x0 + w - 3, y, MAD_LUZ)
    g.rect(x0, y0, x0 + w - 1, y0, MAD_LUZ)       # aresta de cima
    g.rect(x0, y0, x0, y0 + h - 1, MAD_LUZ)
    g.rect(x0 + w - 1, y0, x0 + w - 1, y0 + h - 1, MAD_ESC)
    g.rect(x0, y0 + h - 1, x0 + w - 1, y0 + h - 1, MAD_ESC)
    for cx, cy in ((x0, y0), (x0 + w - 2, y0), (x0, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
        g.rect(cx, cy, cx + 1, cy + 1, FER)       # cantoneiras
        g.put(cx, cy, FER_LUZ)
    if marca:                                     # marca de tinta (a coroa do Rei, apagada)
        mx, my = x0 + w // 2 - 2, y0 + h // 2 - 1
        g.mapa(mx, my, ["o.o.o", "ooooo"], {"o": MAD_MEIO})


def caixotes(var):
    g = G(32, 32)
    if var == 0:
        _caixote(g, 1, 17, 15, 14, True)
        _caixote(g, 16, 19, 14, 12, False)
        _caixote(g, 6, 5, 13, 12, False)
    else:
        _caixote(g, 1, 13, 18, 18, True)
        _caixote(g, 19, 22, 11, 9, False)
        _caixote(g, 20, 13, 9, 9, False)
    return g.contorna(CONT)
