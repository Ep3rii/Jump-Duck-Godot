"""Imagens PIL: tira 1:1 de uma animacao e a folha ampliada com todas as tiras."""
from itertools import product

from PIL import Image


def _cola_quadro(img, q, x0):
    for y, x in product(range(q.h), range(q.w)):
        c = q.px[y][x]
        if c is not None:
            img.putpixel((x0 + x, y), tuple(c))


def tira_pil(qs):
    w, h = qs[0].w, qs[0].h
    img = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    for i, q in enumerate(qs):
        _cola_quadro(img, q, i * w)
    return img


def _cola_tira(folha, t, y, n_quadros):
    fw = t.width // n_quadros
    for i in range(n_quadros):
        folha.alpha_composite(t.crop((i * fw, 0, (i + 1) * fw, t.height)), (2 + i * (fw + 1), y))


def salva_folha(tiras, n_quadros, escala, caminho):
    """Folha: cada tira com 1 px entre quadros, fundo de ceu, ampliada 'escala' vezes."""
    larg = max(t.width + n_quadros for t in tiras.values()) + 4
    alt = sum(t.height + 3 for t in tiras.values()) + 2
    folha = Image.new("RGBA", (larg, alt), (118, 194, 246, 255))
    y = 2
    for t in tiras.values():
        _cola_tira(folha, t, y, n_quadros)
        y += t.height + 3
    folha.resize((folha.width * escala, folha.height * escala), Image.NEAREST).save(caminho)
