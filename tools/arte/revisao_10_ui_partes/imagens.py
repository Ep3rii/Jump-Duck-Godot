"""Grade -> imagem PIL (1:1), tiras, conferencia da paleta e GIFs de previa do lote 10."""
import os
from itertools import product

from PIL import Image

from revisao_10_ui_partes.cores import PAL


def rgba(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def img(q):
    h, w = len(q), len(q[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, x in product(range(h), range(w)):
        if q[y][x] is not None:
            im.putpixel((x, y), rgba(q[y][x]))
    return im


def tira(qs):
    w, h = len(qs[0][0]), len(qs[0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    for i, q in enumerate(qs):
        im.alpha_composite(img(q), (i * w, 0))
    return im


def conferir(nome, im):
    probs = 0
    for p in (im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()):
        if p[3] not in (0, 255):
            probs += 1
        elif p[3] == 255 and "%02x%02x%02x" % p[:3] not in PAL:
            probs += 1
    if probs:
        print("AVISO %s: %d pixels fora da paleta ou com meia transparencia" % (nome, probs))
    return probs


def amplia(im, s=4):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


def sobre(im, cor):
    fundo = Image.new("RGBA", im.size, rgba(cor))
    fundo.alpha_composite(im)
    return fundo


def salva_gif(pasta, nome, qs, fundo, ms=70, s=6):
    frames = [amplia(sobre(img(q), fundo), s).convert("RGB") for q in qs]
    frames[0].save(os.path.join(pasta, nome), save_all=True, append_images=frames[1:],
                   duration=ms, loop=0)
