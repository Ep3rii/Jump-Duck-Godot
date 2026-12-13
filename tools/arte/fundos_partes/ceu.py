"""Nuvens, sol (16 quadros) e lua."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from estilo import Desenho, P
from fundos_partes.cores import E
from fundos_partes.grade import amplia

NUVENS = {
    "nuvem_grande": (192, 64, [(40, 44, 36, 18), (84, 30, 44, 26), (130, 38, 40, 22), (162, 48, 26, 14)],
                     (10, 44, 172, 18)),
    "nuvem_media": (128, 48, [(30, 32, 26, 13), (62, 22, 30, 18), (96, 30, 26, 14)], (8, 32, 112, 14)),
    "nuvem_pequena": (80, 32, [(22, 20, 18, 9), (46, 14, 20, 12), (62, 22, 14, 8)], (6, 20, 68, 10)),
}
SOL, SOL_BORDA, SOL_BRILHO, RAIO = E["fee761"], E["feae34"], E["ffffff"], E["fee761"]


def nuvem(nome):
    w, h, bolas, base = NUVENS[nome]
    d = Desenho(w, h)
    for cx, cy, rx, ry in bolas:
        d.elipse(cx, cy, rx, ry, P["nuvem"], "nuvem")
    d.rect(*base, P["nuvem"], "nuvem")
    d.sombra("nuvem", P["nuvem_sombra"], dx=0, dy=max(4, h // 9))
    # cantos de baixo arredondados
    cv = d.cv
    yb = base[1] + base[3] - 1
    for x, y in [(base[0], yb), (base[0] + 1, yb), (base[0], yb - 1),
                 (base[0] + base[2] - 1, yb), (base[0] + base[2] - 2, yb), (base[0] + base[2] - 1, yb - 1)]:
        cv.px[y][x] = None
    return cv


def sol(quadro):
    """Sol de 48x48 px do jogo desenhado direto em pixels (simetrico nos 4 quadrantes): disco
    amarelo com anel laranja de 1 px, brilho branco em cima/esquerda e 8 raios em direcoes FIXAS
    (retos de 2 px de largura, diagonais em escada) que so pulsam o comprimento."""
    S = 48
    cv = Canvas(S, S)
    fase = 2 * math.pi * quadro / 16.0
    lr = 3 + int(round(1.5 + 1.5 * math.sin(fase)))   # raios retos: 3..6 px
    ld = 2 + int(round(1.0 - 1.0 * math.sin(fase)))   # diagonais (fase oposta): 2..4 px
    for j, i in product(range(S // 2), range(S // 2)):
        cor = _cor_sol(i, j, lr, ld)
        if cor is None:
            continue
        for x, y in ((S // 2 + i, S // 2 + j), (S // 2 - 1 - i, S // 2 + j),
                     (S // 2 + i, S // 2 - 1 - j), (S // 2 - 1 - i, S // 2 - 1 - j)):
            cv.px[y][x] = cor
    for x, y in ((17, 16), (18, 16), (16, 17), (17, 17), (16, 18)):  # brilho (luz de cima/esquerda)
        cv.px[y][x] = SOL_BRILHO
    return amplia(cv)


def _cor_sol(i, j, lr, ld):
    """Cor do pixel (i, j) do quadrante de baixo/direita (None = vazio)."""
    R, D0 = 11.5, 14
    d = math.hypot(i + 0.5, j + 0.5)
    if d <= R:
        return SOL_BORDA if d > R - 1.15 else SOL
    if (j == 0 and D0 <= i < D0 + lr) or (i == 0 and D0 <= j < D0 + lr):
        return RAIO
    if i == j and 10 <= i < 10 + ld:
        return RAIO
    return None


def lua():
    """Lua crescente de 32x32 px do jogo desenhada direto em pixels: a mordida fica na diagonal
    exata (as duas pontas saem iguais e afinadas) e nao sobra pixel solto."""
    S = 32
    cv = Canvas(S, S)
    cheio = set()
    for y, x in product(range(S), range(S)):  # cobertura de 4x4 amostras por pixel: as pontas afinam sozinhas
        if _amostras_lua(x, y) >= 7:
            cheio.add((x, y))
    # nenhum pixel solto (sem vizinho de lado) nas pontas
    cheio = {p for p in cheio if any((p[0] + dx, p[1] + dy) in cheio
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, y in cheio:
        cv.px[y][x] = E["ffffff"]
    return amplia(cv)


def _amostras_lua(x, y):
    c, r, m, rm = 16.0, 11.0, 5.0, 10.5
    n = 0
    for sy, sx in product(range(4), range(4)):
        px, py = x + (sx + 0.5) / 4, y + (sy + 0.5) / 4
        if math.hypot(px - c, py - c) <= r and math.hypot(px - c - m, py - c + m) > rm:
            n += 1
    return n
