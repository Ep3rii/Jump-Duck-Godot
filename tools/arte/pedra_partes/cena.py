"""Previas do tileset de pedra: o atlas dos blocos ampliado e uma cena da torre (parede de fundo,
coluna, janela, tocha, blocos escolhidos pela regra do auto-tile do jogo e o pato parado)."""
import os
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.leitura import load_png
from pixelkit.paleta import hexc

MAPA = [
    "#######......###########",
    "#.......................",
    "#.......................",
    "#.............###.......",
    "#.......................",
    "#...##..............#...",
    "#...................#...",
    "#.........#.....#####...",
    "#.........#.....#####...",
    "####......#...##########",
    "########..#...##########",
    "########################",
    "########################",
]
LAJES_SOLTAS = (32, 33, 34)
POSICOES_DO_PATO = ((9 * 32 - 96, 9 * 32 - 31), (17 * 32, 7 * 32 - 31))


def _amplia_bloco(cv, g, ox, oy, escala):
    for y, x, sy, sx in product(range(32), range(32), range(escala), range(escala)):
        c = g[y][x]
        if c is not None:
            cv.px[oy + y * escala + sy][ox + x * escala + sx] = c


def atlas(blocos, escala):
    cv = Canvas(4 * 32 * escala, 9 * 32 * escala)
    for i, g in blocos.items():
        _amplia_bloco(cv, g, (i % 4) * 32 * escala, (i // 4) * 32 * escala, escala)
    return cv


def indice(cheio, x, y, linhas):
    """Mesma regra de AutoTileGrama.tile_para."""
    def tem(cx, cy):
        return cy >= linhas or (cx, cy) in cheio
    up, dn, lf, rt = tem(x, y - 1), tem(x, y + 1), tem(x - 1, y), tem(x + 1, y)
    h = abs((x * 73856093) ^ (y * 19349663)) % 100
    if not up:
        if not dn:
            return 7 if (not lf and not rt) else (8 if not lf else (10 if not rt else 9))
        if not lf and not rt:
            return 25
        if not lf:
            return 4
        if not rt:
            return 6
        return [16, 17, 18, 19][h % 4] if h < 35 else 5
    if not dn:
        return 27 if (not lf and not rt) else (28 if not lf else (30 if not rt else 29))
    if not lf and not rt:
        return 26
    if not lf:
        return 12
    if not rt:
        return 14
    if not tem(x - 1, y - 1):
        return 11
    if not tem(x + 1, y - 1):
        return 24
    h2 = abs((x * 73856093) ^ (y * 19349663) ^ (7 * 83492791)) % 100
    return [20, 21, 22, 23][h2 % 4] if h2 < 22 else 13


def _cola_bloco(cv, g, ox, oy):
    for yy, xx in product(range(32), range(32)):
        if g[yy][xx] is not None:
            cv.px[oy + yy][ox + xx] = g[yy][xx]


def _fundo_da_torre(cv, w, h, fundo):
    parede = load_png(os.path.join(fundo, "parede.png"))
    for y, x in product(range(0, h, 128), range(0, w, 128)):
        cv.blit(parede, x, y)
    cv.blit(load_png(os.path.join(fundo, "coluna.png")), 400, 32)
    cv.blit(load_png(os.path.join(fundo, "coluna.png")), 400, 160)
    jan = load_png(os.path.join(fundo, "janela.png"))
    for yy, xx in product(range(70, 150), range(210, 258)):
        cv.px[yy][xx] = hexc("273465")
    cv.blit(jan, 198, 52)
    tocha = load_png(os.path.join(fundo, "tocha.png"))
    for yy, xx in product(range(64), range(32)):
        c = tocha.px[yy][xx]
        if c is not None:
            cv.px[120 + yy][560 + xx] = c


def _cola_pato(cv, pato, px0, py0):
    """Pato parado do jogo (tira ampliada 4x), amostrado de volta para a grade de 32."""
    for yy, xx in product(range(32), range(32)):
        c = pato.px[yy * 4 + 1][xx * 4 + 1]
        if c is not None:
            cv.px[py0 + yy][px0 + xx] = c


def cena(blocos, arte, pasta):
    cols, linhas = len(MAPA[0]), len(MAPA)
    W, H = cols * 32, linhas * 32
    cv = Canvas(W, H)
    _fundo_da_torre(cv, W, H, os.path.join(arte, "fundo"))
    cheio = {(x, y) for y, row in enumerate(MAPA) for x, ch in enumerate(row) if ch == "#"}
    for (x, y) in cheio:
        _cola_bloco(cv, blocos[indice(cheio, x, y, linhas)], x * 32, y * 32)
    for i, t in enumerate(LAJES_SOLTAS):
        _cola_bloco(cv, blocos[t], (5 + i) * 32 + 16, 6 * 32)
    pato = load_png(os.path.join(arte, "pato_parado.png"))
    for (px0, py0) in POSICOES_DO_PATO:
        _cola_pato(cv, pato, px0, py0)
    big = Canvas(W * 2, H * 2)
    big.blit(cv, 0, 0, 2)
    big.save(os.path.join(pasta, "pedra_cena.png"))
