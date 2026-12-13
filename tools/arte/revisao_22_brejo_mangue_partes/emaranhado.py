"""Parte afogada do mangue: o emaranhado do miolo (mangue_raizes) e o fim dele com as pontas
penduradas no vao de mergulho (mangue_pontas)."""
import math

from revisao_22_brejo_mangue_partes.cores import AF, AF_CONT, AF_ESC, AF_LUZ, LW, M0, M1
from revisao_22_brejo_mangue_partes.grade import grade

RAIZES_CRUZADAS = ((11, 1), (17, -1), (23, 1), (29, -1), (35, 1))
PONTAS = [(3, 9, 0), (4, 6, 9), (11, 7, 3), (15, 11, 12), (20, 5, 6), (25, 12, 1), (30, 8, 10),
          (34, 6, 4), (38, 10, 13), (43, 8, 7), (44, 5, 2)]


def _raiz_cruzada(g, h, x0, incl):
    for y in range(h):
        x = M0 + 1 + (x0 - M0 - 1 + incl * (y // 2)) % (M1 - M0 - 1)
        g[y][x] = AF
        if (x + 1) < M1:
            g[y][x + 1] = AF_LUZ if (y + x0) % 4 == 0 else AF


def raizes():
    w, h = LW, 16
    g = grade(w, h)
    for y in range(h):
        for x in range(M0 + 1, M1):
            g[y][x] = AF_ESC
        g[y][M0] = AF_CONT
        g[y][M1] = AF_CONT
    # raizes cruzando (periodo 16 na vertical)
    for x0, incl in RAIZES_CRUZADAS:
        _raiz_cruzada(g, h, x0, incl)
    # raizes finas dos lados
    for xr in (4, 43):
        for y in range(h):
            g[y][xr] = AF
            g[y][xr - 1] = AF_CONT
            g[y][xr + 1] = AF_CONT
    return g


def _contorno_dos_lados(g, w, x, y):
    for xx in (x - 1, x + 1):
        if 0 <= xx < w and g[y][xx] is None:
            g[y][xx] = AF_CONT


def _ponta(g, f, w, h, x0, comp, fase):
    s = math.sin(2 * math.pi * (f + fase) / 16.0)
    for y in range(0, comp):
        balanca = 1 if s > 0.3 and y > comp // 2 else 0
        balanca -= 1 if s < -0.3 and y > comp // 2 else 0
        x = x0 + balanca
        if not 0 <= x < w:
            continue
        g[y][x] = AF if y < comp - 1 else AF_LUZ
        _contorno_dos_lados(g, w, x, y)
    # ponta fechada embaixo
    xe = x0 + (1 if s > 0.3 else (-1 if s < -0.3 else 0))
    if 0 <= xe < w and comp < h:
        g[comp][xe] = AF_CONT


def pontas(f):
    w, h = LW, 16
    g = grade(w, h)
    # fim irregular do emaranhado (linhas 0..2)
    for x in range(M0, M1 + 1):
        fundo = 1 + (1 if math.sin(x * 1.3) > 0.2 else 0) + (1 if x % 5 == 0 else 0)
        for y in range(0, fundo):
            g[y][x] = AF_ESC
        g[fundo][x] = AF_CONT
    for x0, comp, fase in PONTAS:
        _ponta(g, f, w, h, x0, comp, fase)
    return g
