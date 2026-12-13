"""Imagens do lote 5: PNG 1:1 das tiras (uma linha por estagio de dano) e as folhas de previa."""
from itertools import product

from PIL import Image
from pixelkit.canvas import Canvas

FUNDO_PREVIA = (90, 110, 140, 255)
ESPACO_PREVIA = 2


def png(linhas, path):
    fw, fh = linhas[0][0].w, linhas[0][0].h
    im = Image.new("RGBA", (fw * len(linhas[0]), fh * len(linhas)), (0, 0, 0, 0))
    pix = im.load()
    for li, quadros in enumerate(linhas):
        for qi, cv in enumerate(quadros):
            _pinta(pix, cv, qi * fw, li * fh)
    im.save(path)
    return im


def _pinta(pix, cv, x0, y0):
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c is not None:
            pix[x0 + x, y0 + y] = (c[0], c[1], c[2], 255)


def _imagem(cv):
    t = Image.new("RGBA", (cv.w, cv.h), (0, 0, 0, 0))
    _pinta(t.load(), cv, 0, 0)
    return t


def previa(blocos, path, escala=3):
    """blocos = [(rotulo, [Canvas...])]: uma fileira por bloco sobre fundo azul do ceu."""
    pad = ESPACO_PREVIA
    W = max(len(qs) * (qs[0].w + pad) for _, qs in blocos) + pad
    H = sum(qs[0].h + pad for _, qs in blocos) + pad
    im = Image.new("RGBA", (W, H), FUNDO_PREVIA)
    y = pad
    for _, qs in blocos:
        x = pad
        for cv in qs:
            im.alpha_composite(_imagem(cv), (x, y))
            x += cv.w + pad
        y += qs[0].h + pad
    im = im.resize((W * escala, H * escala), Image.NEAREST)
    im.save(path)


def lado_a_lado(a, b):
    cv = Canvas(a.w + b.w + 4, max(a.h, b.h))
    cv.blit(a, 0, 0)
    cv.blit(b, a.w + 4, 0)
    return cv
