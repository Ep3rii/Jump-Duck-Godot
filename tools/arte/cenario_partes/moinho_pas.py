"""Pas do moinho desenhadas DIRETO em 16x16 (quadro de 96x96 do jogo), entregues ampliadas 2x.

Girar poligonos na grade de 32 e reduzir desfazia a grade das velas e a vara nos angulos
diagonais. Aqui cada angulo e rasterizado no pixel final (centro do pixel dentro do
poligono), com o contorno de 1 px feito no proprio quadro, grade de 1 px tracada por
Bresenham e o cubo carimbado igual em todos os quadros (nao pulsa)."""
import math
from itertools import product

from cenario_partes.retoque16 import VIZINHOS_4, amplia2
from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc

PAS_QUADRO = 192
PAS_QUADROS = 16  # um quarto de volta (as 4 pas sao iguais), 16 quadros

PAS_COR = {
    "vela": hexc("ffffff"), "grade": hexc("c0cbdc"), "esc_vela": hexc("5a6988"),
    "haste": hexc("b86f50"), "esc_haste": hexc("3e2731"), "cubo": hexc("d77643"),
    "cubo_luz": hexc("e4a672"),
}
CUBO = ["..AAAA..",
        ".ACCCCA.",
        "ACLCCCCA",
        "ACCCCCCA",
        "ACCCCCCA",
        "ACCCCCCA",
        ".ACCCCA.",
        "..AAAA.."]
# grade da vela: 1 linha ao longo (meio da vela) e 2 de traves (u, v ao longo / para o lado)
GRADE_VELA = (((11, 7.5), (45, 7.5)), ((22.5, 0), (22.5, 14)), ((33.5, 0), (33.5, 14)))


def _dentro(pt, poli):
    x, y = pt
    ok = False
    n = len(poli)
    for k in range(n):
        x1, y1 = poli[k]
        x2, y2 = poli[(k + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ok = not ok
    return ok


def _bresenham(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _rot(c, u, v, a):
    """Ponto (u ao longo da pa, v para o lado) girado pelo angulo a em volta do centro c."""
    sa, ca = round(math.sin(a), 9), round(math.cos(a), 9)
    return (c + u * sa + v * ca, c - u * ca + v * sa)


def _enche(parte, S, poli, nome):
    xs = [p[0] for p in poli]
    ys = [p[1] for p in poli]
    faixa_y = range(max(0, int(min(ys)) - 1), min(S, int(max(ys)) + 2))
    faixa_x = range(max(0, int(min(xs)) - 1), min(S, int(max(xs)) + 2))
    for y, x in product(faixa_y, faixa_x):
        if _dentro((x + 0.5, y + 0.5), poli):
            parte[y][x] = nome


def _cor_da_parte(parte, S, x, y):
    p = parte[y][x]
    viz = [parte[y + dy][x + dx] if 0 <= x + dx < S and 0 <= y + dy < S else None
           for dx, dy in VIZINHOS_4]
    if p == "haste":
        return PAS_COR["esc_haste"] if any(v != "haste" for v in viz) else PAS_COR["haste"]
    return PAS_COR["esc_vela"] if None in viz else PAS_COR["vela"]


def _traca_grade(px, S, p0, p1):
    for x, y in _bresenham(int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1])):
        if 0 <= x < S and 0 <= y < S and px[y][x] == PAS_COR["vela"]:
            px[y][x] = PAS_COR["grade"]


def _carimba_cubo(px, S):
    """Cubo fixo (8x8 centrado no eixo), igual em todos os quadros."""
    o = S // 2 - 4
    cores = {"A": PAS_COR["esc_haste"], "C": PAS_COR["cubo"], "L": PAS_COR["cubo_luz"]}
    for j, k, ch in [(j, k, ch) for j, row in enumerate(CUBO) for k, ch in enumerate(row) if ch != "."]:
        px[o + j][o + k] = cores[ch]


def moinho_pas16(i):
    S = PAS_QUADRO // 2
    c = S / 2.0
    ang0 = math.radians(90.0 * i / PAS_QUADROS)
    parte = [[None] * S for _ in range(S)]
    px = [[None] * S for _ in range(S)]
    angs = [ang0 + kk * math.pi / 2.0 for kk in range(4)]
    # vela: u 11..45 ao longo da pa, v 0..14 para o lado (encosta na vara, sem fresta de ceu)
    for a in angs:
        _enche(parte, S, [_rot(c, 11, 0, a), _rot(c, 45, 0, a), _rot(c, 45, 14, a), _rot(c, 11, 14, a)], "vela")
    # vara: 4 px de largura (2 de madeira + contorno dos dois lados)
    for a in angs:
        _enche(parte, S, [_rot(c, -2, -2, a), _rot(c, 47, -2, a), _rot(c, 47, 2, a), _rot(c, -2, 2, a)], "haste")
    for y, x in product(range(S), range(S)):
        if parte[y][x] is not None:
            px[y][x] = _cor_da_parte(parte, S, x, y)
    # grade da vela, so no miolo branco
    for a, ((u0, v0), (u1, v1)) in product(angs, GRADE_VELA):
        _traca_grade(px, S, _rot(c, u0, v0, a), _rot(c, u1, v1, a))
    _carimba_cubo(px, S)
    cv = Canvas(S, S)
    cv.px = px
    return amplia2(cv)
