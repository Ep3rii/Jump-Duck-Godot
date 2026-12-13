"""Leitura de PNG para Canvas, devolvendo a arte do jogo na grade que os geradores usam."""
from __future__ import annotations

from pixelkit.canvas import Canvas
from pixelkit.pecas_do_jogo import AMPLIADOS_4X, SEM_REDUCAO, nome_da_peca
from pixelkit.png import decodifica_png
from pixelkit.protecao import caminho_relativo_arte

AMPLIACAO_GRADE_32 = 2   # arquivo 16x16 -> grade de 32
AMPLIACAO_4X_32 = 8      # arquivo 16x16 -> 4x a grade de 32 (AMPLIADOS_4X)


def load_png(path, ampliar=True):
    """Le um PNG de 8 bits (RGB ou RGBA, sem entrelacamento) e devolve uma Canvas."""
    w, h, px = decodifica_png(open(path, "rb").read())
    cv = Canvas(w, h)
    cv.px = px
    rel = caminho_relativo_arte(path)
    if rel is None or not ampliar or nome_da_peca(rel) in SEM_REDUCAO:
        return cv
    # arquivo em 16x16: devolve na grade que os geradores usam (32, ou 4x dela)
    f = AMPLIACAO_4X_32 if nome_da_peca(rel) in AMPLIADOS_4X else AMPLIACAO_GRADE_32
    big = Canvas(w * f, h * f)
    big.blit(cv, 0, 0, f)
    return big
