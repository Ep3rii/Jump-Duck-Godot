"""Grade de pixels (listas de linhas, None = vazio), a imagem dela e a tira de quadros."""
from itertools import product

from PIL import Image


def grade(w, h):
    return [[None] * w for _ in range(h)]


def img(g):
    h, w = len(g), len(g[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, x in product(range(h), range(w)):
        if g[y][x] is not None:
            px[x, y] = g[y][x]
    return im


def tira(quadros):
    ims = [img(q) for q in quadros]
    out = Image.new("RGBA", (ims[0].width * len(ims), ims[0].height), (0, 0, 0, 0))
    for i, q in enumerate(ims):
        out.paste(q, (i * q.width, 0))
    return out


def distintos(qs):
    return len({tuple(tuple(r) for r in g) for g in qs})
