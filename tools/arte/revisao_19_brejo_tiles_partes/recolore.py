"""Copia do tileset de grama com as cores trocadas (e o musgo ralo do brejo)."""
from itertools import product

from revisao_19_brejo_tiles_partes.blocos import T, bloco, coluna_de_grama
from revisao_19_brejo_tiles_partes.cores import c, hx, ruido_da_posicao

PRIMEIRO_BLOCO, FIM_DOS_BLOCOS = 1, 40   # o bloco 0 (quadriculado de referencia) fica igual


def recolore(src, mapa, rala, salt):
    """Copia o tileset trocando as cores pelo mapa. 'rala': a grama do topo fica so com a linha
    de cima continua e fiapos pendurados em ~40% das colunas (o resto vira lama)."""
    im = src.copy()
    px = im.load()
    altura = im.size[1]
    for i in range(PRIMEIRO_BLOCO, FIM_DOS_BLOCOS):
        x0, y0 = bloco(i)
        if y0 >= altura:
            break
        _troca_cores_do_bloco(src, px, x0, y0, mapa)
        if rala:
            _deixa_musgo_ralo(src, px, x0, y0, salt, i)
    return im


def _troca_cores_do_bloco(src, px, x0, y0, mapa):
    for y, x in product(range(T), range(T)):
        p = src.getpixel((x0 + x, y0 + y))
        if p[3] == 0:
            continue
        h = hx(p)
        px[x0 + x, y0 + y] = c(mapa.get(h, h))


def _deixa_musgo_ralo(src, px, x0, y0, salt, i):
    for x in range(T):
        f = coluna_de_grama(src, x0, y0, x)
        if len(f) < 4:
            continue
        if ruido_da_posicao(x0 + x, salt, i) % 10 < 4:
            continue  # fiapo: a franja de musgo fica pendurada
        # duas linhas de musgo (clara e escura), a borda escura e o resto da franja vira lama
        px[x0 + x, y0 + f[2]] = c("265c42")
        px[x0 + x, y0 + f[3]] = c("193c3e")
        for y in f[4:]:
            px[x0 + x, y0 + y] = c("733e39")
