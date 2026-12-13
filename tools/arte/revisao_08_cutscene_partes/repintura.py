"""Repintura de imagens PIL por tabela de cores (degraus de luz do por do sol) e empilhamento
dos degraus na vertical (linha k = degrau k)."""
from itertools import product

from PIL import Image

from revisao_08_cutscene_partes.cores import c

DEGRAUS = 6


def repinta(im, troca):
    out = im.copy()
    px = out.load()
    for y, x in product(range(out.size[1]), range(out.size[0])):
        p = px[x, y]
        if p[3]:
            px[x, y] = c(troca("%02x%02x%02x" % p[:3]))
    return out


def empilha(ims):
    w, h = ims[0].size
    out = Image.new("RGBA", (w, h * len(ims)), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        out.alpha_composite(im, (0, k * h))
    return out


def cores_hex(im):
    w, h = im.size
    px = im.load()
    return {"%02x%02x%02x" % px[x, y][:3] for y in range(h) for x in range(w) if px[x, y][3]}

