"""mangue_tronco: tronco retorcido que emenda na vertical, com musgo e raizes aereas finas."""
import math

from revisao_22_brejo_mangue_partes.cores import (CASCA, CONT, LUZ, LW, M0, M1, MUSGO, MUSGO_ESC,
                                                  SOMBRA)
from revisao_22_brejo_mangue_partes.grade import grade

# Colunas das raizes aereas finas (as mesmas no tronco e na base, ate encontrar a raiz-escora).
RAIZ_AEREA_E = 5
RAIZ_AEREA_D = 42
MUSGO_DO_TRONCO = (((30, 3), (31, 3), (30, 4), (32, 4), (31, 5)),
                   ((28, 10), (29, 10), (29, 11), (30, 11), (28, 12)))


def pinta_raiz_aerea(g, xr, y, cor):
    """1 px de casca da raiz aerea com o contorno dos lados (so onde estava vazio)."""
    g[y][xr] = cor
    for xx in (xr - 1, xr + 1):
        if g[y][xx] is None:
            g[y][xx] = CONT


def _cor_do_tronco(x, y, e, d, var):
    if x == e or x == d:
        cor = CONT
    elif x <= e + 2:
        cor = LUZ if x == e + 1 else CASCA
    elif x >= d - 3:
        cor = SOMBRA
    else:
        cor = CASCA
    # sulcos verticais retorcidos
    k = x - M0
    sulco = (k + int(round(1.2 * math.sin(2 * math.pi * (y + var * 5) / 16.0 + k * 0.9)))) % 6
    if sulco == 0 and e + 2 < x < d - 1:
        return SOMBRA
    if sulco == 3 and e + 2 < x < d - 1 and (y + k) % 4 == 0:
        return LUZ
    return cor


def _linha_do_tronco(g, y, var):
    # beiradas onduladas (periodo 16: emenda na vertical)
    e = M0 + (1 if math.sin(2 * math.pi * (y + 4 * var) / 16.0) > 0.5 else 0)
    d = M1 - (1 if math.sin(2 * math.pi * (y + 9 + 3 * var) / 16.0) > 0.6 else 0)
    for x in range(max(M0, e), min(M1, d) + 1):
        g[y][x] = _cor_do_tronco(x, y, e, d, var)


def tronco(var):
    w, h = LW, 16
    g = grade(w, h)
    for y in range(h):
        _linha_do_tronco(g, y, var)
    # musgo em placas (lado direito, onde fica a umidade)
    for (x, y) in MUSGO_DO_TRONCO[0 if var == 0 else 1]:
        g[y][x] = MUSGO if (x + y) % 2 else MUSGO_ESC
    # raizes aereas finas descendo pelos lados (contorno + 1 px de casca), sempre nas mesmas
    # colunas nos dois quadros: emendam numa raiz so, do topo ate a base (os quadros so variam
    # a casca, o musgo e os sulcos)
    for xr in (RAIZ_AEREA_E, RAIZ_AEREA_D):
        for y in range(h):
            pinta_raiz_aerea(g, xr, y, CASCA if (y + var) % 5 else SOMBRA)
    return g
