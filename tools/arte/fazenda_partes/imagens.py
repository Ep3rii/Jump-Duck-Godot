"""Quadros da fazenda -> imagens (tira PIL, Canvas do gif) e a conferencia de cada quadro."""
from itertools import product

from PIL import Image

from fazenda_partes.cores import PAL
from pixelkit.canvas import Canvas


def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    for (i, qd), y, x in product(enumerate(qs), range(h), range(w)):
        if qd[y][x] is not None:
            im.putpixel((i * w + x, y), qd[y][x])
    return im


def canvas(qd):
    cv = Canvas(len(qd[0]), len(qd))
    for y in range(cv.h):
        for x in range(cv.w):
            cv.px[y][x] = qd[y][x]
    return cv


def _problemas_quadro(i, qd):
    probs = []
    h, w = len(qd), len(qd[0])
    for y, x in product(range(h), range(w)):
        p = qd[y][x]
        if p is None:
            continue
        if p not in PAL:
            probs.append((i, x, y, "cor fora da paleta %r" % (p,)))
        viz = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)
                  and 0 <= x + dx < w and 0 <= y + dy < h and qd[y + dy][x + dx] is not None)
        if viz == 0:
            probs.append((i, x, y, "pixel solto"))
    return probs


def conferir(nome, qs):
    """Cor fora da paleta, alfa parcial e pixel solto (sem nenhum vizinho em 8-viz.)."""
    probs = []
    for i, qd in enumerate(qs):
        probs += _problemas_quadro(i, qd)
    for p in probs[:8]:
        print("AVISO", nome, p)
    return probs
