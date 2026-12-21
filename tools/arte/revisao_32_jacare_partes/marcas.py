"""Marcas dos golpes levados (sem barra de vida): galo, rachadura na cauda e verde apagado."""
from itertools import product

from revisao_32_jacare_partes.cores import BRANCO, JV, JV_ESC, JV_L, JV_S, ROSA, ROSA_ESC, VERDES
from revisao_32_jacare_partes.medidas import H, W
from revisao_32_jacare_partes.pixels import pinta_se, topo

RACHADURA_CAUDA = ((18, 1), (19, 2), (19, 3), (20, 4))   # (coluna, linhas abaixo do topo)
PASSO_TRACEJADO, TRACO = 5, 3   # borda da faixa apagada: 3 colunas escuras a cada 5


def marcas(cv, p):
    if p.dano >= 1:  # galo rosa na nuca, atras da bossa do olho
        t = topo(cv, 58, ("cabeca",))
        pts = {(57, t - 1): ROSA, (58, t - 1): BRANCO, (57, t - 2): ROSA, (58, t - 2): ROSA}
        remendo(cv, pts, ROSA_ESC)
    if p.dano >= 2:  # rachadura na cauda
        for x, dy in RACHADURA_CAUDA:
            t = topo(cv, x - p.corpo_dx, ("corpo",))
            pinta_se(cv, x - p.corpo_dx, t + dy, JV_ESC, VERDES)
    if p.dano >= 4:
        _apaga_o_verde(cv)


def _apaga_o_verde(cv):
    """O verde apagado (sem o tom de luz); a borda da faixa do dorso fica so num tracejado."""
    claros = [(x, y) for y, x in product(range(H), range(W)) if cv.px[y][x] == JV_L]
    borda = [(x, y + 1) for x, y in claros
             if cv.part[y][x] == "corpo" and x % PASSO_TRACEJADO < TRACO]
    for x, y in borda:
        pinta_se(cv, x, y, JV_S, (JV,))
    for x, y in claros:
        cv.px[y][x] = JV


def remendo(cv, pts, contorno, so_vazio_contorno=False):
    """Cola os pixels 'pts' ({(x, y): cor}) com um contorno em volta."""
    for ((x, y), _), (ex, ey) in product(pts.items(), ((1, 0), (-1, 0), (0, 1), (0, -1))):
        nx, ny = x + ex, y + ey
        if (nx, ny) in pts or not (0 <= nx < W and 0 <= ny < H):
            continue
        if so_vazio_contorno and cv.px[ny][nx] is not None:
            continue
        if cv.px[ny][nx] is None or cv.px[ny][nx] in VERDES + (JV_ESC,):
            cv.px[ny][nx] = contorno
    for (x, y), c in pts.items():
        if 0 <= x < W and 0 <= y < H:
            cv.px[y][x] = c
