"""Penas arrepiadas (susto e morte): pontas de 1 px no contorno de cima."""
from revisao_01_pato_partes.cores import A, B, S
from revisao_01_pato_partes.grade16 import copia


def arrepia(g, nivel, dy):
    """Penas arrepiadas: o contorno ganha pontas de 1 px no alto da cabeca e nas costas."""
    out = copia(g)
    topo = min(y for y in range(S) if any(out[y][x] is not None for x in range(S)))
    cols = [x for x in range(S) if out[topo][x] is not None]
    if topo > 0 and cols:
        for x in (cols[0] + 1, cols[-1] - 1)[:nivel]:
            out[topo][x] = B          # tufo de pena: o contorno sobe 1 px nesse ponto
            out[topo - 1][x] = A
    return out
