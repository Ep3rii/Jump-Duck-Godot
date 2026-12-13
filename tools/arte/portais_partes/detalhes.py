"""Detalhes pintados por cima das camadas dos portais: tijolos, aduelas, chao, emblema."""
import math
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import FOLHA_CONT, PEDRA, PRETO, REJUNTE, VERDE
from portais_partes.mascaras import retangulo
from portais_partes.medidas import H, W
from portais_partes.quadro import hash_pixel, put

GAVIAO = [  # emblema do gaviao (asas abertas, cabeca no meio), 7x6
    "#.....#",
    "##.#.##",
    ".#####.",
    "..###..",
    "...#...",
    "..#.#..",
]
LADOS_DO_ANEL = ((1, 0), (-1, 0), (0, -1))


def _cor_tijolo(x, y, ox, oy, bw, bh, cores, rejunte):
    claro, medio, escuro = cores
    r, ry = divmod(y - oy, bh)
    off = (r % 2) * (bw // 2)
    bx, cx = divmod(x - ox + off, bw)
    if ry == bh - 1 or cx == bw - 1:
        return rejunte
    if ry == 0:
        return claro
    if ry == bh - 2 or cx == bw - 2:
        return escuro
    if hash_pixel(bx, r) % 7 == 0:       # um tijolo ou outro mais gasto
        return escuro if (x + y) % 2 else medio
    return medio


def tijolos(q, mask, ox=0, oy=0, bw=8, bh=4, cores=PEDRA, rejunte=REJUNTE, sombra_x=None):
    """Pinta tijolos (como o tileset_pedra) dentro da mascara, por cima da camada ja pintada.
    sombra_x: a partir desta coluna os tijolos ficam um tom mais escuros (lado da sombra)."""
    claro, medio, escuro = cores
    for (x, y) in mask:
        cor = _cor_tijolo(x, y, ox, oy, bw, bh, cores, rejunte)
        if sombra_x is not None and x >= sombra_x and cor != rejunte:
            cor = {claro: medio, medio: escuro}.get(cor, cor)
        put(q, x, y, cor)


def _cor_aduela(x, y, cx, cy, frac, dmin, cores):
    d = math.hypot(x - cx, y - cy)
    fora = d > dmin + 1.5
    if x < cx - 2:
        return cores[0] if fora or frac < 0.4 else cores[1]
    if x > cx + 2:
        return cores[1] if frac < 0.45 else cores[2]
    return cores[0] if fora else cores[1]


def aduelas(q, mask, cx, cy, n=11, cores=PEDRA, rejunte=REJUNTE):
    """Pedras em leque de um arco (aduelas) em volta do centro (cx, cy)."""
    dmin = min(math.hypot(x - cx, y - cy) for (x, y) in mask)
    for (x, y) in mask:
        ang = math.atan2(y - cy, x - cx)            # -pi..0 em cima
        k = (ang + math.pi) / math.pi * n
        frac = k - math.floor(k)
        if frac < 1.0 / max(3, 14 - n) and y < cy:
            cor = rejunte
        else:
            cor = _cor_aduela(x, y, cx, cy, frac, dmin, cores)
        put(q, x, y, cor)


def rejunte_do_anel(q, anel, vao, y_limite):
    """Rejunte em volta das aduelas (dos lados e em cima), fora do vao e acima de y_limite."""
    for (x, y), (ox, oy) in product(anel, LADOS_DO_ANEL):
        p = (x + ox, y + oy)
        if p not in anel and p not in vao and y + oy < y_limite:
            put(q, p[0], p[1], REJUNTE)


def _tufos_de_grama(m, x0, x1):
    for x in range(x0 + 1, x1, 3):
        if not hash_pixel(x, 1) % 3:
            continue
        m.add((x, 59))
        if hash_pixel(x, 2) % 4 == 0:
            m.add((x, 58))


def chao_grama(q, x0, x1, tufos=True, verde=VERDE, terra=True):
    """Faixa de grama de 4 px na base (y 60..63) com tufos em cima."""
    m = retangulo(x0, 60, x1, 63)
    if tufos:
        _tufos_de_grama(m, x0, x1)
    Cam(FOLHA_CONT).add(m, verde).pinta(q)
    if not terra:
        return
    for x in range(x0, x1 + 1):
        put(q, x, 63, "733e39")
        if hash_pixel(x, 5) % 3 == 0:
            put(q, x, 62, "733e39")


def chao_pedra(q, x0, x1, y0=61):
    """Laje de pedra na base (degrau de soleira)."""
    m = retangulo(x0, y0, x1, 63)
    Cam(PRETO).add(m, PEDRA).pinta(q)
    for x, y in product(range(x0, x1 + 1), range(y0 + 1, 64)):
        if (x - x0) % 10 == 9:
            put(q, x, y, REJUNTE)


def _sombra_do_emblema(q, x, y, cor, sombra):
    if 0 <= x < W and q[y][x] not in (None, cor):
        put(q, x, y, sombra)


def emblema(q, x0, y0, cor, sombra=None, mapa=GAVIAO, dx_linha=None):
    pontos = [(j, i) for j, row in enumerate(mapa) for i, ch in enumerate(row) if ch == "#"]
    for j, i in pontos:
        dx = dx_linha(y0 + j) if dx_linha else 0
        put(q, x0 + i + dx, y0 + j, cor)
        if sombra and (j + 1 >= len(mapa) or mapa[j + 1][i] != "#") and y0 + j + 1 < H:
            _sombra_do_emblema(q, x0 + i + dx, y0 + j + 1, cor, sombra)
