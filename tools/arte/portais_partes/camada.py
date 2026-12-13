"""Camada dos portais: mascara de pixels -> material, com contorno e luz automaticos."""
from itertools import product

from portais_partes.cores import CONT
from portais_partes.medidas import VIZINHOS_4
from portais_partes.quadro import put


class Cam:
    """Camada: pixels -> (parte, material). Material = cor fixa ou rampa (claro, medio, escuro).
    pinta(): contorno de 1 px em volta da silhueta inteira (4-vizinhanca) e luz automatica."""

    def __init__(self, contorno=CONT):
        self.px = {}
        self.contorno = contorno

    def add(self, mask, mat, parte=0):
        for p in mask:
            self.px[p] = (parte, mat)
        return self

    def tira(self, mask):
        for p in mask:
            self.px.pop(p, None)
        return self

    def pinta(self, q):
        if self.contorno:
            self._pinta_contorno(q)
        for (x, y), (parte, mat) in self.px.items():
            put(q, x, y, self._cor(x, y, parte, mat))
        return self

    def _pinta_contorno(self, q):
        for (x, y), (ox, oy) in product(self.px, VIZINHOS_4):
            if (x + ox, y + oy) not in self.px:
                put(q, x + ox, y + oy, self.contorno)

    def _mesma(self, x, y, parte):
        v = self.px.get((x, y))
        return v is not None and v[0] == parte

    def _cor(self, x, y, parte, mat):
        """Rampa: borda de cima e da esquerda clara, de baixo e da direita escura (vizinhos da
        mesma parte); cor fixa fica como esta."""
        if not isinstance(mat, tuple):
            return mat
        if not self._mesma(x, y - 1, parte):
            return mat[0]
        if not self._mesma(x, y + 1, parte) or not self._mesma(x + 1, y, parte):
            return mat[2]
        if not self._mesma(x - 1, y, parte):
            return mat[0]
        return mat[1]
