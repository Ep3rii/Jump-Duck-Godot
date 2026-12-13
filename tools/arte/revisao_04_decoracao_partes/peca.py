"""Peca animada do lote 4 (mapa de caracteres que se mexe) e a montagem dos 16 quadros."""
from itertools import product

from revisao_04_decoracao_partes.cores import V4
from revisao_04_decoracao_partes.grade import vazio
from revisao_04_decoracao_partes.movimento import N


class Peca:
    """Mapa de caracteres -> cores, com contorno automatico de 1 px (4-viz.) em volta da
    silhueta JA deslocada. mov(q, lx, ly) -> (dx, dy) inteiros por pixel do mapa."""

    def __init__(self, mapa, cores, x, y, contorno=None, mov=None, base_aberta=False):
        self.mapa, self.cores, self.x, self.y = mapa, cores, x, y
        self.contorno, self.mov, self.base_aberta = contorno, mov, base_aberta

    def pinta(self, qd, q):
        h, w = len(qd), len(qd[0])
        cheio = self._cheio(q)
        if self.contorno is not None and cheio:
            self._contorna(qd, cheio, w, h)
        for (x, y), cor in cheio.items():
            if 0 <= x < w and 0 <= y < h:
                qd[y][x] = cor

    def _cheio(self, q):
        """Pixels do mapa ja deslocados pelo movimento do quadro q -> cor."""
        cheio = {}
        letras = [(lx, ly, ch) for ly, row in enumerate(self.mapa) for lx, ch in enumerate(row)]
        for lx, ly, ch in letras:
            if ch in ". ":
                continue
            dx, dy = self.mov(q, lx, ly) if self.mov else (0, 0)
            cheio[(self.x + lx + dx, self.y + ly + dy)] = self.cores[ch]
        return cheio

    def _contorna(self, qd, cheio, w, h):
        fundo = max(y for _, y in cheio)
        for (x, y), (ox, oy) in product(list(cheio), V4):
            p = (x + ox, y + oy)
            if p in cheio or (self.base_aberta and oy == 1 and y == fundo):
                continue
            if 0 <= p[0] < w and 0 <= p[1] < h:
                qd[p[1]][p[0]] = self.contorno


def anima(w, h, camadas):
    """16 quadros: cada camada e uma Peca ou uma funcao (qd, q) que pinta direto."""
    out = []
    for q in range(N):
        qd = vazio(w, h)
        for cam in camadas:
            cam(qd, q) if callable(cam) else cam.pinta(qd, q)
        out.append(qd)
    return out
