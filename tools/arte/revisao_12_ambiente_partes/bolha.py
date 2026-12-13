"""Vida de uma bolha em 16 quadros: 0-1 nasce, 2-11 sobe oscilando, 12-15 estoura."""
import math

from revisao_12_ambiente_partes.bolha_forma import borda, forma_bolha, gotas, pinta_bolha
from revisao_12_ambiente_partes.cores import BRANCO, CIANO, CONT_B
from revisao_12_ambiente_partes.grade import TAU, put, rd, vazio


def bolha(f, lado):
    """Vida da bolha em 16 quadros (lado = 3, 5 ou 7 px com contorno)."""
    g = vazio()
    base_x = (8 - lado) // 2
    base_y = (8 - lado) // 2
    if lado == 7:
        base_x = base_y = 0
    if f < 2:
        return _nascendo(g, f, lado, base_x, base_y)
    if f < 12:
        return _subindo(g, f - 2, lado, base_x, base_y)
    return _estourando(g, f - 12, lado, base_x, base_y)


def _nascendo(g, f, lado, base_x, base_y):
    """Quadros 0-1: menor que o tamanho final."""
    menor = {3: 1, 5: 3, 7: 5}[lado] if f == 0 else {3: 2, 5: 4, 7: 6}[lado]
    cx = base_x + lado // 2
    cy = base_y + lado // 2 + 1
    if menor == 1:
        put(g, cx, cy, CIANO)
        put(g, cx, cy + 1, CONT_B)
        return g
    if menor == 2:
        for (x, y) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
            put(g, cx - 1 + x, cy - 1 + y, CONT_B)
        put(g, cx - 1, cy - 1, BRANCO)
        return g
    pts = forma_bolha(menor if menor != 4 else 4)
    if menor == 4:
        pts = {(x, y) for y in range(4) for x in range(4)} - {(0, 0), (3, 0), (0, 3), (3, 3)}
    o = (lado - menor) // 2
    pinta_bolha(g, pts, base_x + o, base_y + o + 1, math.radians(-135 + 40 * f), vazada=lado == 7)
    return g


def _achatamento(lado, c2):
    """(sx, sy) da bolha media/grande: achata (mais larga e mais baixa) ou estica."""
    if lado <= 3:
        return 0, 0
    if c2 > 0.55:
        return 1, 1
    if c2 < -0.55:
        return -1, -1
    return 0, 0


def _subindo(g, k, lado, base_x, base_y):
    """Quadros 2-11 (k = 0..9): sobe oscilando, achata e estica, o brilho anda."""
    u = k / 10.0
    dx = rd(0.95 * math.sin(TAU * u))
    dy = rd(0.6 * math.sin(TAU * u * 2 + 1.0))
    c2 = math.cos(TAU * u * 2 + 0.6)
    sx, sy = _achatamento(lado, c2)
    pts = forma_bolha(lado, sx, sy)
    ang = math.radians(-135 + 36 * math.sin(TAU * u) + 18 * k)
    ox = max(0, min(8 - (lado + sx), base_x + dx + (0 if sx >= 0 else 1)))
    oy = max(0, min(8 - (lado - sy), base_y + dy + (1 if sy > 0 else 0)))
    if lado == 3:
        return _pequena_subindo(g, k, pts, ox, oy)
    pinta_bolha(g, pts, ox, oy, ang, vazada=True)
    return g


def _pequena_subindo(g, k, pts, ox, oy):
    """Bolha pequena: o brilho troca de lugar e ela vira losango/quadradinho."""
    if k % 3 == 2:
        pts = {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)} - {(2, 0), (0, 2)}
    for (x, y) in pts:
        put(g, ox + x, oy + y, CONT_B)
    gx, gy = [(1, 1), (0, 1), (1, 0), (1, 1), (1, 1)][k % 5]
    put(g, ox + gx, oy + gy, BRANCO if k % 2 == 0 else CIANO)
    if k % 4 == 1:
        put(g, ox + 1, oy + 1, BRANCO)
    return g


def _estourando(g, k, lado, base_x, base_y):
    """Quadros 12-15 (k = 0..3): a pele estica e clareia, depois vira pingos."""
    cx, cy = base_x + (lado - 1) / 2.0, base_y + (lado - 1) / 2.0
    if k == 0:
        return _pele_esticada(g, lado, base_x, base_y)
    n = {3: 4, 5: 6, 7: 8}[lado]
    raio = (lado / 2.0) + (k - 1) * (0.9 if lado > 3 else 0.7)
    if k == 1:
        gotas(g, cx, cy, k, n, raio - 0.4, [BRANCO, CIANO])
        gotas(g, cx, cy, k, n, raio - 1.4, [CIANO], fase=0.35 + math.pi / n) if lado == 7 else None
    elif k == 2:
        gotas(g, cx, cy + 0.3, k, n, raio, [CIANO, CONT_B], fase=0.5)
    else:
        gotas(g, cx, cy + 1.0, k, max(2, n // 2), raio + 0.3, [CONT_B, CIANO], fase=0.8)
    return g


def _pele_esticada(g, lado, base_x, base_y):
    """Anel todo branco com o contorno abrindo em cima."""
    pts = forma_bolha(lado, 1 if lado > 3 else 0, 1 if lado > 3 else 0)
    oy = base_y + 1
    for (x, y) in borda(pts):
        put(g, base_x + x, oy + y, CIANO if y > 0 else BRANCO)
    dentro = pts - borda(pts)
    for (x, y) in borda(dentro) if dentro else []:
        put(g, base_x + x, oy + y, BRANCO)
    return g
