"""Grade de cores em hex (None = transparente) e a conversao para imagem e tira."""
from itertools import product

from PIL import Image
from revisao_17_caixa_partes.cores import rgba


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(q, x, y, cor):
    if 0 <= y < len(q) and 0 <= x < len(q[0]):
        q[y][x] = cor


def cheios_da_forma(forma, marcas="X"):
    """Posicoes (x, y) da forma em texto cujo caractere esta em 'marcas' (linha a linha)."""
    return [(x, y) for y, r in enumerate(forma) for x, ch in enumerate(r) if ch in marcas]


def img(q):
    h, w = len(q), len(q[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, x in product(range(h), range(w)):
        if q[y][x] is not None:
            im.putpixel((x, y), rgba(q[y][x]))
    return im


def tira(quadros):
    w, h = quadros[0].size
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.alpha_composite(q, (i * w, 0))
    return im
