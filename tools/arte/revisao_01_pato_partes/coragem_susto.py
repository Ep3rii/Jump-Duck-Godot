"""Cutscene inicial: coragem (agacha, estufa o peito, ergue a asa) e susto (pula para tras arrepiado)."""
from revisao_01_pato_partes.arrepio import arrepia
from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.cores import A
from revisao_01_pato_partes.pose import BX, FR, P


def coragem():
    seq = [
        # by sq hx hy asa cauda olho bico peito
        (0, 0, 0, 0, "f0", "n", "o", "f", 0),
        (1, 0, 0, 0, "f2", "n", "o", "f", 0),
        (1, 1, 0, 0, "f3", "b", "bravo", "f", 0),
        (2, 0, 0, 1, "f4", "b", "bravo", "f", 0),
        (2, 1, 0, 1, "f2", "b", "fechado", "f", 0),
        (1, 0, 0, 0, "meia", "n", "bravo", "f", 1),
        (0, 0, 0, -0, "meia2", "c", "bravo", "m", 1),
        (0, 0, 0, 0, "alta", "c", "bravo", "a", 1),
        (0, 0, 0, 0, "alta2", "cc", "bravo", "a", 1),
        (0, 0, 0, 0, "viva", "cc", "bravo", "m", 1),
        (0, 0, -1, 0, "viva", "cc", "bravo", "f", 1),
        (0, 0, -1, 0, "alta3", "c", "bravo", "f", 1),
        (0, 0, -1, 0, "viva", "c", "meio", "f", 1),
        (0, 0, -1, 0, "viva", "n", "p", "f", 1),
        (0, 0, -1, 0, "viva", "b", "bravo", "f", 1),
        (0, 0, -1, 0, "alta3", "cc", "bravo", "f", 1),
    ]
    out = []
    for i, (by, sq, hx, hy, a, ca, o, bi, pe) in enumerate(seq):
        out.append(P(by=by, sq=sq, hx=hx, hy=hy, asa=a, cauda=ca, olho=o, bico=bi, peito=pe,
                     pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
    return out


def susto():
    # pula para tras com as penas arrepiadas, olho arregalado, bico aberto; volta tremendo
    seq = [
        # bx by hy asa cauda olho bico pernas arrepio
        (0, 0, 0, "f0", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (0, 1, 0, "f2", "n", "arregalado", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (0, 0, -1, "alta", "cc", "arregalado", "a", ((5, 4, 14, BX), (8, 8, 14, BX)), 1),
        (-1, 0, -1, "alta3", "cc", "arregalado", "a", ((5, 4, 13, BX), (8, 7, 13, BX)), 1),
        (-1, 0, -1, "alta2", "cc", "arregalado", "a", ((5, 4, 13, BX), (8, 8, 13, BX)), 2),
        (-1, 1, 0, "alta", "cc", "arregalado", "a", ((5, 4, 14, FR), (8, 8, 14, FR)), 2),
        (-1, 2, 0, "meia2", "c", "arregalado", "m", ((5, 4, 14, FR), (8, 9, 14, FR)), 1),
        (-1, 1, 0, "meia", "c", "arregalado", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 1, 0, "alta", "cc", "arregalado", "a", ((5, 5, 14, FR), (8, 8, 14, FR)), 2),
        (-1, 1, 0, "alta2", "cc", "arregalado", "a", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 0, 0, "meia2", "c", "arregalado", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 0, 0, "meia", "c", "o", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f3", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f2", "n", "p", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f1", "b", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f4", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
    ]
    out = []
    for bx, by, hy, a, ca, o, bi, pp, arr in seq:
        bx = bx + 1  # sobra 1 px a esquerda para recuar
        pts = []
        if arr:
            # penas arrepiadas: pontinhas no alto da cabeca e nas costas
            topo = 0 + by + hy
            pts = [(bx + 9, topo - 1 + 1, A), (bx + 11, topo - 1 + 1, A)] if arr == 1 else \
                  [(bx + 8, topo, A), (bx + 10, topo, A), (bx + 2, 6 + by - 1, A)]
        g = pato(P(bx=bx, by=by, hy=hy, asa=a, cauda=ca, olho=o,
                   bico=bi, pt=pp[0], pf=pp[1]))
        out.append(g if not pts else arrepia(g, arr, by + hy))
    return out
