"""Grade de pixels das pecas, a tira de quadros e a contagem de desenhos distintos."""
from itertools import product

from PIL import Image
from pixelkit.contorno import contorna


class G:
    """Grade de pixels (None = vazio)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def put(self, x, y, cor):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = cor

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.p[y][x]
        return None

    def linha(self, x0, y0, x1, y1, cor, grossura=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n * 2) + 1):
            t = i / (n * 2)
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            for k in range(grossura):
                self.put(x + k, y, cor)

    def contorna(self, cor, sem_baixo=False):
        contorna(self.p, cor, sem_baixo=sem_baixo)
        return self

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y, x in product(range(self.h), range(self.w)):
            if self.p[y][x] is not None:
                px[x, y] = self.p[y][x]
        return im

    def chave(self):
        return tuple(tuple(r) for r in self.p)


def tira(gs):
    w, h = gs[0].w, gs[0].h
    out = Image.new("RGBA", (w * len(gs), h), (0, 0, 0, 0))
    for i, g in enumerate(gs):
        out.paste(g.img(), (i * w, 0))
    return out


def distintos(gs):
    return len({g.chave() for g in gs})
