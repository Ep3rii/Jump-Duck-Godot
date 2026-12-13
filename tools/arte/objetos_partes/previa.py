"""Tiras de quadros e a folha de previa do lote de objetos."""
import os
from itertools import product

from pixelkit.canvas import Canvas

FUNDO_PREVIA = (118, 194, 246, 255)
ESCALA_PREVIA = 3


def tira(qs):
    w, h = qs[0].w, qs[0].h
    cv = Canvas(w * len(qs), h)
    for i, q in enumerate(qs):
        cv.blit(q, i * w, 0)
    return cv


def folha(p, pasta_saida):
    """Grava pasta_saida/objetos.png: uma tira por peca, ampliada ESCALA_PREVIA vezes."""
    tiras = [tira(qs) for qs in p.values()]
    W = max(t.w for t in tiras) + 8
    H = sum(t.h + 6 for t in tiras) + 4
    cv = Canvas(W, H)
    for y, x in product(range(H), range(W)):
        cv.px[y][x] = FUNDO_PREVIA
    y = 4
    for t in tiras:
        cv.blit(t, 4, y)
        y += t.h + 6
    big = Canvas(W * ESCALA_PREVIA, H * ESCALA_PREVIA)
    big.blit(cv, 0, 0, ESCALA_PREVIA)
    big.save(os.path.join(pasta_saida, "objetos.png"))
