"""Grade de pixels das pecas (None = vazio) e o volume com luz da esquerda (rampa)."""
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

    def rect(self, x0, y0, x1, y1, cor):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, cor)

    def linha(self, x0, y0, x1, y1, cor):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1):
            t = i / n
            self.put(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, cor)

    def mapa(self, x0, y0, linhas, cores):
        celulas = ((i, j, ch) for j, lin in enumerate(linhas) for i, ch in enumerate(lin))
        for i, j, ch in celulas:
            if ch in cores:
                self.put(x0 + i, y0 + j, cores[ch])

    def contorna(self, cor, **kw):
        contorna(self.p, cor, **kw)
        return self

    def espelha(self):
        g = G(self.w, self.h)
        g.p = [list(reversed(r)) for r in self.p]
        return g

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y, x in product(range(self.h), range(self.w)):
            if self.p[y][x] is not None:
                px[x, y] = self.p[y][x]
        return im

    def chave(self):
        return tuple(tuple(r) for r in self.p)


def _indice_rampa(x, x0, x1, n):
    t = (x - x0 + 0.5) / float(x1 - x0 + 1)
    k = min(n - 1, int(t * n * 0.999)) if n > 2 else (0 if t < 0.6 else 1)
    if x1 - x0 >= 3 and x == x0:
        k = 0
    return k


def rampa(g, spans, cores):
    """Volume com luz da esquerda: cada linha y -> (x0, x1) pintada de cores[0] (lado claro)
    ate cores[-1] (lado da sombra) pela posicao na linha."""
    n = len(cores)
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            g.put(x, y, cores[_indice_rampa(x, x0, x1, n)])
