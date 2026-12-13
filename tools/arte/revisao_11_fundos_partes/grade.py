"""Quadro de pixels esparso (dict (x, y) -> cor) e a tira de quadros lado a lado."""
from PIL import Image

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
V8 = V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


class Grade:
    """Quadro de pixels (dict (x, y) -> cor RGBA)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = {}

    def put(self, x, y, cor):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        if cor is None:
            self.px.pop((x, y), None)
        else:
            self.px[(x, y)] = cor

    def get(self, x, y):
        return self.px.get((x, y))

    def contorno_dentro(self, mask, cor):
        """Repinta de 'cor' os pixels de 'mask' que encostam (4 vizinhos) fora dela."""
        for x, y in mask:
            if any((x + dx, y + dy) not in mask for dx, dy in V4):
                self.put(x, y, cor)

    def contorno_fora(self, cor, alvo=None):
        """Anel de 1 px por fora da silhueta inteira (4 vizinhos)."""
        cheio = set(self.px) if alvo is None else alvo
        vizinhos = ((x + dx, y + dy) for x, y in cheio for dx, dy in V4)
        anel = {n for n in vizinhos
                if n not in cheio and 0 <= n[0] < self.w and 0 <= n[1] < self.h}
        for x, y in anel:
            self.px[(x, y)] = cor

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = im.load()
        for (x, y), cor in self.px.items():
            d[x, y] = cor
        return im


def tira(quadros):
    w, h = quadros[0].w, quadros[0].h
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.paste(q.img(), (i * w, 0))
    return im
