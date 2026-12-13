"""Logo "JUMP DUCK" (16 quadros de 128x32): JUMP branco, DUCK amarelo, cada letra balancando 1 px
com fase propria e um brilho diagonal passando, com uma faisca acompanhando o brilho."""
import math

from revisao_10_ui_partes.cores import (AMAR, AMAR_L, BRANCO, CINZA, CINZA_L, LARANJA, MOLDURA, N,
                                         TAU)
from revisao_10_ui_partes.grade import contorno, mascara, put, sombra_baixo, vazio

LOGO_W, LOGO_H = 128, 32
LETRAS_LOGO = {
    "J": ["...########", "...########", "...########", "......###..", "......###..",
          "......###..", "......###..", "......###..", "......###..", "......###..",
          "......###..", "###...###..", "###...###..", "###...###..", "###...###..",
          "#########..", ".#######...", "..#####...."],
    "U": ["###.....###"] * 15 + ["####...####", ".#########.", "..#######.."],
    "M": ["####.....####", "#####...#####", "######.######", "#############",
          "###.#####.###", "###..###..###", "###...#...###"] + ["###.......###"] * 11,
    "P": ["#########..", "##########.", "###########", "###....####", "###.....###",
          "###.....###", "###....####", "###########", "##########.", "#########.."]
         + ["###........"] * 8,
    "D": ["########...", "#########..", "##########.", "###...#####", "###....####"]
         + ["###.....###"] * 8
         + ["###....####", "###...#####", "##########.", "#########..", "########..."],
    "C": ["..########.", ".##########", "###########", "####....###"] + ["###........"] * 10
         + ["####....###", "###########", ".##########", "..########."],
    "K": ["###.....###", "###....####", "###...####.", "###..####..", "###.####...",
          "#######....", "######.....", "#####......", "#####......", "######.....",
          "#######....", "###.####...", "###..####..", "###...####.", "###....####",
          "###.....###", "###.....###", "###.....###"],
}
LOGO_TEXTO = "JUMP DUCK"
LOGO_ESPACO = 2
LOGO_TOPO = 5
LARGURA_DO_ESPACO = 6
PRIMEIRA_LETRA_AMARELA = 5   # indice do "D" em LOGO_TEXTO
TONS_BRANCO = (BRANCO, CINZA_L, CINZA)      # luz, metade de baixo, beirada de baixo/direita
TONS_AMARELO = (AMAR_L, AMAR, LARANJA)


def _posicoes_das_letras():
    """x de cada letra (None no espaco) e o deslocamento que centraliza o texto."""
    xs, x = [], 0
    for ch in LOGO_TEXTO:
        if ch == " ":
            x += LARGURA_DO_ESPACO
            xs.append(None)
            continue
        xs.append(x)
        x += len(LETRAS_LOGO[ch][0]) + LOGO_ESPACO
    total = x - LOGO_ESPACO
    return xs, (LOGO_W - total) // 2


def _cor_da_letra(px, py, pts, hl, amarelo):
    claro, metade_baixo, escuro = TONS_AMARELO if amarelo else TONS_BRANCO
    cor = claro if py < hl // 2 else metade_baixo
    if (px, py + 1) not in pts:
        cor = escuro
    elif (px + 1, py) not in pts and py >= hl // 2:
        cor = escuro
    if (px, py - 1) not in pts or ((px - 1, py) not in pts and py < hl // 2):
        cor = BRANCO
    return cor


def _pinta_letra(q, ch, x0, y0, faixa, amarelo):
    pts = mascara(LETRAS_LOGO[ch])
    hl = len(LETRAS_LOGO[ch])
    for (px, py) in pts:
        cor = _cor_da_letra(px, py, pts, hl, amarelo)
        gx, gy = x0 + px, y0 + py
        # brilho: faixa diagonal de 3 px (inclinada para a direita) passando pelas letras
        d = gx - faixa + gy // 2
        if 0 <= d < 4 and (px, py + 1) in pts:
            cor = BRANCO if d < 2 else (AMAR_L if amarelo else BRANCO)
        put(q, gx, gy, cor)


def _faisca(q, f, faixa):
    """Faisca de 4 pontas acompanhando o brilho, em cima da letra que ele cruza."""
    sx = faixa + 1
    if not 4 <= sx <= LOGO_W - 5:
        return
    cy = next((y for y in range(LOGO_H) if q[y][sx] is not None), None)
    if cy is None or cy < 3:
        return
    sy = cy - 1
    put(q, sx, sy - 1, BRANCO)
    if f % 2 == 0:
        put(q, sx - 1, sy - 1, AMAR_L)
        put(q, sx + 1, sy - 1, AMAR_L)
        put(q, sx, sy - 2, AMAR_L)


def logo_quadro(f):
    t = f / N
    xs, ox = _posicoes_das_letras()
    q = vazio(LOGO_W, LOGO_H)
    faixa = -14 + f * 10                       # brilho diagonal: posicao da faixa neste quadro
    k = 0
    for i, ch in enumerate(LOGO_TEXTO):
        if ch == " ":
            continue
        dy = round(math.sin(TAU * t - k * 0.8) * 1.2)
        dy = max(-1, min(1, dy))
        k += 1
        _pinta_letra(q, ch, ox + xs[i], LOGO_TOPO + dy, faixa, i >= PRIMEIRA_LETRA_AMARELA)
    q = contorno(q, MOLDURA, diagonal=True)
    q = sombra_baixo(q, MOLDURA, 2)
    _faisca(q, f, faixa)
    return q


def logo():
    return [logo_quadro(f) for f in range(N)]
