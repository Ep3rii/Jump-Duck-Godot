"""Tela de resultado: comemora (pulinhos com as asas no alto) e tonto (estrelas girando)."""
import math

from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.cores import AMAR, AMAR_CL, N, S
from revisao_01_pato_partes.grade16 import desloca, pinta
from revisao_01_pato_partes.pose import BX, FR, P


def comemora():
    # pulinhos com as asas para cima (laco): agacha, sobe, asas no alto batendo, desce
    seq = [
        # by sq asa cauda olho bico pernas (subida = pernas mais curtas)
        (1, 0, "meia", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (1, 0, "meia2", "b", "feliz", "f", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, "alta", "c", "feliz", "a", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "alta3", "cc", "feliz", "a", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "viva", "cc", "feliz", "a", ((5, 5, 14, BX), (8, 8, 14, BX))),
        (0, 0, "alta2", "cc", "feliz", "a", ((5, 4, 14, BX), (8, 8, 14, BX))),
        (0, 0, "viva", "c", "feliz", "m", ((5, 4, 13, FR), (8, 8, 13, FR))),
        (0, 0, "alta3", "c", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "alta", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (1, 0, "meia2", "b", "o", "f", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, "alta2", "c", "o", "a", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "viva", "cc", "o", "a", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "alta3", "cc", "feliz", "a", ((5, 4, 14, BX), (8, 8, 14, BX))),
        (0, 0, "viva", "cc", "feliz", "m", ((5, 5, 14, BX), (8, 9, 14, BX))),
        (0, 0, "alta2", "c", "feliz", "m", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "meia2", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    # no ar o pato sobe 1-2 px: desloca o quadro todo para cima (os pes saem do chao)
    sobe = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0]
    out = []
    for i, (by, sq, a, ca, o, bi, pp) in enumerate(seq):
        g = pato(P(by=by + 1, sq=sq, asa=a, cauda=ca, olho=o, bico=bi, pt=pp[0], pf=pp[1]))
        out.append(desloca(g, 0, -sobe[i]) if sobe[i] else g)
    return out


TONTO_BALANCO = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, -1]
TONTO_CABECA = [0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0]
TONTO_CAUDA = ["n", "c", "cc", "c", "n", "b", "b", "n", "n", "c", "cc", "c", "n", "b", "n", "n"]


def tonto():
    # cambaleia para frente e para tras, olho rodando, estrelinhas girando em volta da cabeca
    out = []
    for i in range(N):
        bx = TONTO_BALANCO[i]
        pt = (5, 5 - bx, 14, FR)
        pf = (8, 8 - bx + (1 if i % 8 < 4 else 0), 14, FR)
        g = pato(P(bx=bx, by=2, hy=TONTO_CABECA[i], cauda=TONTO_CAUDA[i], olho="roda", fase_olho=i,
                   asa="f%d" % (i % 5), bico="m" if i % 4 == 2 else "f", pt=pt, pf=pf))
        pts = [(x, y, cor) for x, y, cor in _estrelas(i, bx) if 0 <= x < S and 0 <= y < S and g[y][x] is None]
        out.append(pinta(g, pts))
    return out


def _estrelas(i, bx):
    """3 estrelas girando numa elipse em volta da cabeca (linhas 0-2)."""
    pts = []
    for k in range(3):
        ang = (i / 16.0 + k / 3.0) * 2 * math.pi
        x = int(round(9 + bx + 5 * math.cos(ang)))
        y = int(round(1 + 1.2 * math.sin(ang)))
        if math.sin(ang) > 0:   # estrela da frente: cruz de 3x3 (miolo claro)
            pts += [(x, y, AMAR_CL), (x - 1, y, AMAR), (x + 1, y, AMAR), (x, y - 1, AMAR),
                    (x, y + 1, AMAR)]
        else:                   # a de tras, menor, passa atras da cabeca
            pts.append((x, y, AMAR))
    return pts
