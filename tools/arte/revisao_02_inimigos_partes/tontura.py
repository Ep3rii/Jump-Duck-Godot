"""Tontura: 3 estrelinhas girando (quadro 12x12, centro (6,6) = topo da cabeca)."""
import math

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_02_inimigos_partes.cores import AMARELO, BRANCO, ESC, OURO

CRUZ_DA_ESTRELA = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


def _estrela(cv, alterna, frente, cx, cy):
    if frente > 0.35:      # na frente: cruz de 5 px com miolo branco
        for dx, dy in CRUZ_DA_ESTRELA:
            cv.set(cx + dx, cy + dy, AMARELO)
        cv.set(cx, cy, BRANCO)
    elif frente > -0.5:    # no meio: 2 px
        cv.set(cx, cy, AMARELO)
        cv.set(cx + (1 if alterna else 0), cy + (0 if alterna else 1), AMARELO)
    else:                  # atras: 1 px
        cv.set(cx, cy, OURO)


def tontura(i):
    """3 estrelinhas amarelas girando numa elipse em volta de (6,6); a da frente maior."""
    cv = Canvas(12, 12)
    estrelas = []
    for j in range(3):
        a = 2 * math.pi * (i / 16.0 + j / 3.0)
        x = 5.5 + math.cos(a) * 3.6
        y = 5.5 + math.sin(a) * 1.6
        estrelas.append((math.sin(a), x, y))
    # o 2o px da estrela do meio vai para o lado nos quadros impares e para baixo nos pares (a
    # conta antiga era (i + j) % 2 com o j que sobrava do laco acima, sempre 2)
    alterna = i % 2
    for frente, x, y in sorted(estrelas):
        _estrela(cv, alterna, frente, int(round(x)), int(round(y)))
    contorna(cv, ESC)
    return cv
