"""Utilidades dos quadros 16x16 dos itens: copia, contorno, estrelinha em cruz, quadros
repetidos e leitura de um PNG ja gravado."""
import os
from itertools import product

from PIL import Image

from revisao_03_itens_partes.cores import AMAR, BRANCO
from torre_rei_partes.mascaras import V4, borda_fora, pinta, vazio

N = 16


def copia(qd):
    return [row[:] for row in qd]


def lado(qd):
    return len(qd[0]), len(qd)


def contorno(qd, cor, sem_baixo=False):
    """Anel de 1 px (4 vizinhos) em volta de tudo que esta pintado."""
    w, h = lado(qd)
    cheio = {(x, y) for y in range(h) for x in range(w) if qd[y][x] is not None}
    pinta(qd, [p for p in borda_fora(cheio, sem_baixo) if 0 <= p[0] < w and 0 <= p[1] < h], cor)


def cruz(qd, x, y, braco, miolo=BRANCO, cor=AMAR, ponta=None, so_vazio=False):
    """Estrelinha em cruz: miolo, bracos de 'braco' px (o ultimo na cor 'ponta')."""
    w, h = lado(qd)

    def put(px, py, cc):
        if 0 <= px < w and 0 <= py < h and (not so_vazio or qd[py][px] is None):
            qd[py][px] = cc
    put(x, y, miolo)
    for i in range(1, braco + 1):
        cc = ponta if (ponta is not None and i == braco and braco > 1) else cor
        for dx, dy in V4:
            put(x + dx * i, y + dy * i, cc)


def distintos(nome, qs):
    vistos = {}
    for i, q in enumerate(qs):
        k = tuple(tuple(r) for r in q)
        vistos.setdefault(k, []).append(i)
    rep = [v for v in vistos.values() if len(v) > 1]
    if rep:
        print("AVISO %s: quadros repetidos %s" % (nome, rep))
    return len(vistos)


def png_quadros(arte, nome, fw=16):
    """Quadros de fw px de largura de assets/sprites/arte/<nome>.png (pasta 'arte')."""
    im = Image.open(os.path.join(arte, nome + ".png")).convert("RGBA")
    out = [vazio(fw, im.height) for _ in range(im.width // fw)]
    for q, y, x in product(range(len(out)), range(im.height), range(fw)):
        p = im.getpixel((q * fw + x, y))
        if p[3]:
            out[q][y][x] = p
    return out
