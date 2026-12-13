"""Fardo de feno com o contorno externo trocado para 3e2731 (como a caixa)."""
from itertools import product

from revisao_03_itens_partes.cores import CONT
from revisao_03_itens_partes.quadros import png_quadros
from torre_rei_partes.mascaras import V4


def feno(arte):
    """O fardo atual (feno.png) com o contorno externo trocado para 3e2731, como a caixa; o
    733e39 que ficar no miolo (pe das cordas) continua como sombra interna."""
    qd = png_quadros(arte, "feno")[0]
    w, h = 16, 16
    for y, x in product(range(h), range(w)):
        if qd[y][x] is None:
            continue
        if any(not (0 <= x + dx < w and 0 <= y + dy < h) or qd[y + dy][x + dx] is None
               for dx, dy in V4):
            qd[y][x] = CONT
    return qd
