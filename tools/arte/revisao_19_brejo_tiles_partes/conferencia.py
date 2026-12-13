"""Conferencia dos tilesets: tamanho, alfa 0/255, paleta e a mesma silhueta do de grama."""
from itertools import product

from revisao_19_brejo_tiles_partes.cores import PAL, hx

TAMANHO = (64, 160)


def confere(im, nome, src):
    """src: o tileset_grama.png de origem (a silhueta tem de ser a mesma)."""
    assert im.size == TAMANHO, (nome, im.size)
    for p in im.getdata():
        if p[3] not in (0, 255):
            raise SystemExit("%s: alfa fora de 0/255" % nome)
        if p[3] and p[:3] not in PAL:
            raise SystemExit("%s: cor fora da Endesga 32: %s" % (nome, hx(p)))
    for y, x in product(range(TAMANHO[1]), range(TAMANHO[0])):
        if (src.getpixel((x, y))[3] > 0) != (im.getpixel((x, y))[3] > 0):
            raise SystemExit("%s: silhueta diferente do tileset de grama em %d,%d" % (nome, x, y))
    print("%-24s ok (64x160, paleta, alfa, mesma silhueta)" % nome)
