"""Detalhes pintados dentro de um bloco: grumos, pontos, poca e raiz."""
from itertools import product

from revisao_19_brejo_tiles_partes.blocos import T, bloco, topo_do_bloco
from revisao_19_brejo_tiles_partes.cores import c, hx, ruido_da_posicao


def manchas(im, i, cor_base, cor, dens, salt, so_y=None, largura=1):
    """Grumos de 'largura' px 'cor' sobre os pixels 'cor_base' do bloco i (pela posicao, sempre
    iguais; o grumo nao passa da beira do bloco)."""
    x0, y0 = bloco(i)
    px = im.load()
    for y, x in product(range(T), range(T)):
        if so_y and not (so_y[0] <= y < so_y[1]):
            continue
        if hx(px[x0 + x, y0 + y]) != cor_base:
            continue
        if ruido_da_posicao(x + 3 * i, y, salt) % dens == 0:
            _grumo(px, x0 + x, y0 + y, T - x, cor_base, cor, largura)


def _grumo(px, gx, gy, ate_a_beira, cor_base, cor, largura):
    for k in range(min(largura, ate_a_beira)):
        if hx(px[gx + k, gy]) == cor_base:
            px[gx + k, gy] = c(cor)


def pinta(im, i, pontos, cor, so_sobre=None):
    x0, y0 = bloco(i)
    px = im.load()
    for x, y in pontos:
        dentro = 0 <= x < T and 0 <= y < T
        if dentro and (so_sobre is None or hx(px[x0 + x, y0 + y]) in so_sobre):
            px[x0 + x, y0 + y] = c(cor)


def poca(im, i, xa, xb):
    """Poca rasa afundada no topo do bloco entre as colunas xa..xb: agua escura com brilho, a
    margem de musgo continua dos lados."""
    pts_borda, pts_agua = [], []
    for x in range(xa, xb + 1):
        t = topo_do_bloco(im, i, x)
        pts_agua += [(x, t + 1), (x, t + 2)]
        if x in (xa, xb):
            pts_borda += [(x, t + 1), (x, t + 2)]
        pts_borda.append((x, t + 3))
    pinta(im, i, pts_agua, "3a4466")
    pinta(im, i, [(x, topo_do_bloco(im, i, x) + 1) for x in range(xa + 2, xb - 1)], "5a6988")
    pts_luz = [(xa + 2, topo_do_bloco(im, i, xa + 2) + 1), (xb - 3, topo_do_bloco(im, i, xb - 3) + 2)]
    pinta(im, i, pts_luz, "8b9bb4")
    pinta(im, i, pts_borda, "3e2731")


def raiz(im, i, pontos):
    """Raiz clara (b86f50) com a barriga escura (3e2731) logo embaixo, so sobre a lama."""
    pinta(im, i, [(x, y + 1) for x, y in pontos], "3e2731", so_sobre={"733e39", "b86f50"})
    pinta(im, i, pontos, "b86f50", so_sobre={"733e39", "3e2731"})
