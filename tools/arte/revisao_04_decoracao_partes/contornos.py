"""Moinho e celeiro do cenario.py com o contorno externo na familia 3e2731."""
from itertools import product

from revisao_04_decoracao_partes.cores import C_BICHO, V4, c
from revisao_04_decoracao_partes.grade import anel_para, corta, de_canvas2
from revisao_04_decoracao_partes.pecas_do_cenario import pecas_do_cenario


def _moldura_da_janela(g):
    """Contorno 3e2731 em volta do vidro e do peitoril."""
    vidro = c("3a4466")
    H, W = len(g), len(g[0])
    jan = {(x, y) for y in range(H) for x in range(W) if g[y][x] == vidro}
    xs = [x for x, _ in jan]
    ys = [y for _, y in jan]
    x0, x1, y1 = min(xs), max(xs), max(ys)
    for y, x in product((y1 + 1, y1 + 2), range(x0 - 2, x1 + 3)):   # peitoril: logo embaixo
        if g[y][x] in (c("ffffff"), c("b86f50")):
            jan.add((x, y))
    for (x, y), (dx, dy) in product(list(jan), V4):
        p = (x + dx, y + dy)
        if p not in jan and g[p[1]][p[0]] not in (None, C_BICHO):
            g[p[1]][p[0]] = C_BICHO


def moinho_corpo():
    g = de_canvas2(pecas_do_cenario()["moinho_corpo"])
    anel_para(g, C_BICHO)
    _moldura_da_janela(g)
    return [g]


def moinho_pas():
    tira = de_canvas2(pecas_do_cenario()["moinho_pas"])
    qs = [corta(tira, i * 96, 96) for i in range(16)]
    for g in qs:
        anel_para(g, C_BICHO)
    return qs


def celeiro():
    g = de_canvas2(pecas_do_cenario()["celeiro"])
    anel_para(g, C_BICHO)
    return [g]
