"""Efeitos em volta do jacare: estrelas de tontura, pingos, gotas, POW do impacto e bolha.
Todos so entram no vazio e a 1 px da borda do quadro."""
import math
from itertools import product

from revisao_32_jacare_partes.cores import AMARELO, AZUL, AZUL_ESC, BRANCO, CIANO, OURO, PRETO
from revisao_32_jacare_partes.medidas import H, W
from revisao_32_jacare_partes.pixels import dentro, livre

_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def estrela(cv, cx, cy):
    """Estrela de tontura em "+" com contorno 181425; so se couber inteira no vazio."""
    miolo = [(cx, cy), (cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)]
    anel = {(x + ex, y + ey) for (x, y), (ex, ey) in product(miolo, _V4)
            if (x + ex, y + ey) not in miolo}
    if not livre(cv, miolo) or not all(dentro(x, y) for x, y in anel):
        return False
    for x, y in anel:
        if cv.px[y][x] is None:
            cv.px[y][x] = PRETO
    for x, y in miolo:
        cv.px[y][x] = AMARELO
    cv.px[cy][cx] = BRANCO
    return True


def orbita(cv, cx, cy, rx, ry, angs):
    for an in angs:
        estrela(cv, cx + int(round(rx * math.cos(an))), cy + int(round(ry * math.sin(an))))


def pingo(cv, x, y):
    """Respingo de 1x2 sem contorno (branco em cima, ciano embaixo), so no vazio."""
    if not livre(cv, [(x, y), (x, y + 1)]):
        return False
    cv.px[y][x] = BRANCO
    cv.px[y + 1][x] = CIANO
    return True


def gota(cv, x, y):
    """Lagrima / gota de suor de 2x2 com contorno 124e89 (so no vazio)."""
    pts = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
    anel = {(a + ex, b + ey) for a, b in pts for ex, ey in _V4} - set(pts)
    if not livre(cv, pts) or not all(dentro(a, b) for a, b in anel):
        return False
    for a, b in anel:
        if cv.px[b][a] is None:
            cv.px[b][a] = AZUL_ESC
    cv.px[y][x] = BRANCO
    cv.px[y][x + 1] = CIANO
    cv.px[y + 1][x] = CIANO
    cv.px[y + 1][x + 1] = AZUL
    return True


def pow_(cv, cx, cy, r):
    """Estrela do impacto (POW): miolo branco, pontas amarelas/ouro, contorno 181425."""
    pts = {(cx, cy): BRANCO}
    for (dx, dy), t in product(((0, -1), (1, 0), (-1, 0), (0, 1)), range(1, r + 1)):
        pts[(cx + dx * t, cy + dy * t)] = BRANCO if t == 1 and r > 2 else (AMARELO if t < r else OURO)
    for (dx, dy), t in product(((1, -1), (-1, -1), (1, 1), (-1, 1)), range(1, r - 1)):
        pts[(cx + dx * t, cy + dy * t)] = AMARELO
    pts = {k: v for k, v in pts.items() if 2 <= k[0] < W - 2 and 2 <= k[1] < H - 2}
    for (x, y), (ex, ey) in product(list(pts), _V4):
        n = (x + ex, y + ey)
        if n not in pts and 0 <= n[0] < W and 0 <= n[1] < H and cv.px[n[1]][n[0]] is None:
            cv.px[n[1]][n[0]] = PRETO
    for (x, y), c in pts.items():
        cv.px[y][x] = c


def bolha(cv, x, y):
    """Bolhinha de 3x3 (anel branco/ciano com contorno 124e89) no vazio."""
    anel = [(x + 1, y), (x, y + 1), (x + 2, y + 1), (x + 1, y + 2)]
    fora = [(x + 1, y - 1), (x, y), (x + 2, y), (x - 1, y + 1), (x + 3, y + 1), (x, y + 2),
            (x + 2, y + 2), (x + 1, y + 3)]
    if not livre(cv, anel + [(x + 1, y + 1)] + fora):
        return False
    for a, b in fora:
        cv.px[b][a] = AZUL_ESC
    for a, b in anel:
        cv.px[b][a] = BRANCO
    cv.px[y + 1][x + 1] = CIANO
    return True
