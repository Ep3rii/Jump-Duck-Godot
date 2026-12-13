"""Camadas das pecas da fazenda: mapa de caracteres -> cores, com contorno automatico em volta
da silhueta (4-vizinhanca) e o balanco do vento (1 px nas linhas de cima, fase propria)."""
import math
from itertools import product

N = 16  # quadros por animacao (a exigencia e 15 ou mais)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Camada:
    """mapa: lista de strings (um caractere por pixel, '.' = vazio); cores: {char: cor}.
    (x, y) = canto de cima/esquerda no quadro. contorno: cor do contorno automatico (None = sem).
    fase: fase do balanco (0..1). dobra: as linhas do mapa ACIMA dela andam o balanco inteiro
    (as de baixo ficam paradas, presas ao chao). amp: px do balanco (1). base_aberta: nao fecha
    o contorno embaixo (a peca entra na terra / no embrulho)."""

    def __init__(self, mapa, cores, x, y, contorno=None, fase=None, dobra=None, amp=1,
                 base_aberta=False, sobe=None):
        self.mapa, self.cores, self.x, self.y = mapa, cores, x, y
        self.contorno, self.fase, self.dobra, self.amp = contorno, fase, dobra, amp
        self.base_aberta = base_aberta
        self.sobe = sobe          # fase de um sobe-e-desce de 1 px (cabecas de flor)

    def desvio(self, q, linha):
        dx = dy = 0
        if self.fase is not None and (self.dobra is None or linha < self.dobra):
            dx = round(self.amp * math.sin(2 * math.pi * (q / N + self.fase)))
        if self.sobe is not None:
            dy = 1 if math.sin(2 * math.pi * (q / N + self.sobe)) > 0.6 else 0
        return dx, dy

    def pinta(self, quadro, q):
        cheio = self._cheio(q)
        if self.contorno is not None:
            _poe(quadro, ((p, self.contorno) for p in self._borda(cheio)))
        _poe(quadro, cheio.items())

    def _cheio(self, q):
        cheio = {}
        for ly, row in enumerate(self.mapa):
            dx, dy = self.desvio(q, ly)
            cheio.update({(self.x + lx + dx, self.y + ly + dy): self.cores[ch]
                          for lx, ch in enumerate(row) if ch not in ". "})
        return cheio

    def _borda(self, cheio):
        fundo_y = max(y for _, y in cheio) if cheio else 0
        borda = set()
        for (x, y), (ox, oy) in product(cheio, V4):
            p = (x + ox, y + oy)
            if p in cheio:
                continue
            if self.base_aberta and oy == 1 and y == fundo_y:
                continue
            borda.add(p)
        return borda


def _poe(quadro, itens):
    """Pinta (posicao, cor) que caem dentro do quadro."""
    w, h = len(quadro[0]), len(quadro)
    for (x, y), cor in itens:
        if 0 <= x < w and 0 <= y < h:
            quadro[y][x] = cor


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def monta(w, h, camadas, q):
    qd = vazio(w, h)
    for cam in camadas:
        if callable(cam):
            cam(qd, q)
        else:
            cam.pinta(qd, q)
    return qd


def anima(w, h, camadas):
    return [monta(w, h, camadas, q) for q in range(N)]
