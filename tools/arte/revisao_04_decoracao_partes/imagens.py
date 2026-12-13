"""Quadros do lote 4 (grades RGBA) -> imagens: tira 1:1 (PIL), Canvas do gif e conferencia."""
from itertools import product

from PIL import Image

from pixelkit.canvas import Canvas
from revisao_04_decoracao_partes.cores import PAL


def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    px = im.load()
    for i, y, x in product(range(len(qs)), range(h), range(w)):
        if qs[i][y][x] is not None:
            px[i * w + x, y] = tuple(qs[i][y][x])
    return im


def canvas(qd):
    cv = Canvas(len(qd[0]), len(qd))
    for y, x in product(range(cv.h), range(cv.w)):
        cv.px[y][x] = qd[y][x]
    return cv


def conferir(nome, qs):
    probs = [(i, x, y, p) for i, qd in enumerate(qs) for y, row in enumerate(qd)
             for x, p in enumerate(row) if p is not None and (tuple(p) not in PAL or p[3] != 255)]
    for p in probs[:5]:
        print("AVISO cor fora da paleta", nome, p)
    return len(probs)
