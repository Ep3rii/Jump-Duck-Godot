"""Particulas que giram: folha, pena, pelo e pedrinha (quadros 8x8, desenho centrado em (4,4)).

Particulas pequenas (o gaviao solta 12-14 de uma vez): folha e pena cabem em 6x5 contando o
contorno; pelo e pedrinha em 4x4 contando o contorno (miolo de 2x2 com luz de cima/esquerda)."""
import math

from revisao_12_ambiente_partes.cores import (AMAR, AMAR_L, BRANCO, CINZA, CINZA_E, CINZA_EE,
                                              CINZA_L, CONT, CONT_F, LARANJA, LARANJA_E, MAD,
                                              MAD_E, MAD_L, PALHA_L, VERDE, VERDE_E, VERDE_L)
from revisao_12_ambiente_partes.grade import N, TAU, contorno, put, rd, vazio


def rasteriza(pontos, ang, ox=3.5, oy=3.5, esc_x=1.0):
    """pontos: [(u, v, cor)] em coordenadas da peca (u ao longo do comprimento). Gira por 'ang',
    achata a largura por esc_x (virar de lado) e devolve {(x, y): cor} centrado em (ox, oy)."""
    out = {}
    ca, sa = math.cos(ang), math.sin(ang)
    for (u, v, cor) in pontos:
        v2 = v * esc_x
        x = ox + u * ca - v2 * sa
        y = oy + u * sa + v2 * ca
        p = (rd(x), rd(y))
        if p not in out or cor[3] == 254:
            out[p] = cor
    return out


def amostra_folha(clara, rib, sombra, L=1.4, larg=0.85):
    pts = []
    u = -L
    while u <= L:
        meia = larg * math.sqrt(max(0.0, 1 - (u / L) ** 2)) * (1.0 if u < 0.7 else 0.75)
        v = -meia
        while v <= meia:
            cor = clara if v < -0.2 else (rib if abs(v) <= 0.2 else sombra)
            pts.append((u, v, cor))
            v += 0.1
        u += 0.1
    return pts


def para_grade(pix):
    g = vazio()
    for (x, y), cor in pix.items():
        put(g, x, y, cor)
    return g


def folha(f, verde):
    t = f / N
    ang = TAU * t + 0.3
    vira = math.cos(TAU * t * 1.5 + 0.4)        # vira de lado 1,5 vez por volta
    esc = 0.45 + 0.55 * abs(vira)
    if verde:
        frente = (VERDE_L, VERDE, VERDE)
        verso = (VERDE, VERDE_E, VERDE_E)
    else:
        frente = (AMAR_L, AMAR, AMAR)
        verso = (AMAR, LARANJA, LARANJA)
    cores = frente if vira >= 0 else verso
    g = para_grade(rasteriza(amostra_folha(*cores), ang, esc_x=esc))
    contorno(g, CONT_F)
    return g


def _amostra_pena(lado):
    pts = []
    u = -1.6
    while u <= 1.6:
        # vexilo de um lado so (pena assimetrica): largo no meio, fino na ponta
        larg = 0.9 * math.sin(math.pi * (u + 1.6) / 3.2) ** 0.8
        v = 0.0
        while v <= larg:
            cor = PALHA_L if (u > 0.9) else (MAD if v > 0.45 else MAD_L)
            pts.append((u, v * lado, cor))
            v += 0.1
        u += 0.1
    pts.append((-1.6, 0.0, MAD_E))             # canhao (raiz escura)
    return pts


def pena(f):
    t = f / N
    ang = TAU * t - 0.6
    vira = math.cos(TAU * t * 2 + 0.2)
    esc = 0.5 + 0.5 * abs(vira)
    lado = 1 if vira >= 0 else -1
    g = para_grade(rasteriza(_amostra_pena(lado), ang, esc_x=esc))
    contorno(g, CONT)
    return g


def miudo(cells, cores, extra=None):
    """Particula de miolo 2x2 na celula (x 3-4, y 3-4), contornada: no maximo 4x4."""
    g = vazio()
    for (x, y), cor in zip(cells, cores):
        put(g, 3 + x, 3 + y, cor)
    if extra:
        for (x, y), cor in extra:
            put(g, 3 + x, 3 + y, cor)
    contorno(g, CONT)
    return g


# Pelo: tufinho de 2-3 px (raiz escura, ponta clara) girando. Quadros pares: o tufo de 2 px
# apontando para 8 direcoes (de lado); impares: o tufo de 3 px dobrado em L entre elas.
PELO_TRACOS = [
    [(0, 0), (1, 0)], [(0, 0), (1, 0), (1, 1)],
    [(0, 0), (1, 1)], [(1, 0), (1, 1), (0, 1)],
    [(0, 0), (0, 1)], [(0, 0), (0, 1), (1, 1)],
    [(1, 0), (0, 1)], [(1, 1), (0, 1), (0, 0)],
    [(1, 0), (0, 0)], [(1, 1), (1, 0), (0, 0)],
    [(1, 1), (0, 0)], [(0, 1), (0, 0), (1, 0)],
    [(0, 1), (0, 0)], [(0, 1), (1, 1), (1, 0)],
    [(0, 1), (1, 0)], [(1, 0), (0, 0), (0, 1)],
]


def pelo(f, branco):
    claro, meio, escuro = (BRANCO, CINZA_L, CINZA) if branco else (AMAR, LARANJA, LARANJA_E)
    tr = PELO_TRACOS[f]
    cores = [escuro, claro] if len(tr) == 2 else [escuro, meio, claro]
    return miudo(tr, cores)


# Pedrinha: miolo 2x2 que gira (inteira, de quina e de lado em 2x1) com a lasca escura (5a6988 ou
# 3a4466) dando a volta; a luz fica sempre de cima/esquerda (o pixel mais em cima/esquerda e o claro).
PEDRA_FORMAS = {
    "Q": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "a": [(0, 0), (1, 0), (0, 1)], "b": [(0, 0), (1, 0), (1, 1)],
    "c": [(1, 0), (0, 1), (1, 1)], "d": [(0, 0), (0, 1), (1, 1)],
    "H": [(0, 0), (1, 0)], "V": [(0, 0), (0, 1)],
}
#   (forma, lasca: indice da celula escura ou None)
PEDRA_QUADROS = [("Q", None), ("b", None), ("V", None), ("c", 2), ("Q", 3), ("d", None),
                 ("H", None), ("a", 2), ("Q", 2), ("c", None), ("V", 1), ("b", 2),
                 ("Q", 1), ("a", None), ("H", 1), ("d", 2)]


def pedrinha_voa(f):
    forma, lasca = PEDRA_QUADROS[f]
    cells = PEDRA_FORMAS[forma]
    soma = [x + y for x, y in cells]
    cores = []
    for i, (x, y) in enumerate(cells):
        if x + y == min(soma):
            cor = CINZA_L
        elif x + y == max(soma) and len(cells) > 2:
            cor = CINZA_E
        else:
            cor = CINZA
        if lasca is not None and i == lasca and cor != CINZA_L:
            cor = CINZA_EE if cor == CINZA_E else CINZA_E
        cores.append(cor)
    return miudo(cells, cores)
