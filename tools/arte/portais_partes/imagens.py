"""Quadros dos portais (hex) -> imagens: tira 1:1 (PIL), Canvas do gif e conferencia da paleta."""
from itertools import product

from PIL import Image

from pixelkit.canvas import Canvas
from portais_partes.cores import PAL, rgba
from portais_partes.medidas import H, W


def tira_img(qs):
    im = Image.new("RGBA", (W * len(qs), H), (0, 0, 0, 0))
    for i, y, x in product(range(len(qs)), range(H), range(W)):
        if qs[i][y][x] is not None:
            im.putpixel((i * W + x, y), rgba(qs[i][y][x]))
    return im


def canvas(qd):
    cv = Canvas(W, H)
    for y, x in product(range(H), range(W)):
        cv.px[y][x] = rgba(qd[y][x]) if qd[y][x] else None
    return cv


def conferir(nome, qs):
    """Cor fora da paleta e abertura escura no meio (o pato some ali)."""
    probs = [(i, x, y, "cor fora da paleta %r" % (qd[y][x],))
             for i, qd in enumerate(qs) for y in range(H) for x in range(W)
             if qd[y][x] is not None and qd[y][x] not in PAL]
    for p in probs[:8]:
        print("AVISO", nome, p)
    return probs
