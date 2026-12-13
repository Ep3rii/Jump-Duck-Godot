"""Previa dos inimigos comuns: folha com ceu/grama e o pato ao lado para comparar o tamanho, e
GIFs de cada animacao."""
import os
from itertools import product

from inimigos_partes.animacoes import grito16
from inimigos_partes.aves import aguia, gaviaozinho
from pixelkit.canvas import Canvas
from pixelkit.gif import save_gif
from pixelkit.leitura import load_png
from pixelkit.paleta import hexc

ESCALA = 4
CEU, GRAMA = hexc("76c2f6"), hexc("28b228")
LINHAS = [("raposa", True), ("jacare", True), ("gaviaozinho", False), ("aguia", False)]
FUNDO_GIF = (118, 194, 246)


def _faixa(cv, y0, alt, chao):
    """Fundo de uma linha: ceu, com 6 linhas de grama embaixo nos bichos de chao."""
    for y in range(y0, y0 + alt):
        cv.px[y][:] = [GRAMA if (chao and y >= y0 + alt - 6) else CEU] * cv.w


def _pato(cv, pato, y0, base):
    """O pato (amostrado da folha 4x) a esquerda, com os pes na base da linha."""
    for yy, xx in product(range(32), range(32)):
        c = pato.px[yy * 4 + 1][xx * 4 + 1]
        if c is not None and base - 31 + yy >= y0:
            cv.px[base - 31 + yy][6 + xx] = c


def _folha_png(p, caminho_pato, caminho):
    W = 44 + max(sum(q.w + 8 for q in p[n]) for n, _ in LINHAS) + 8
    alturas = [max(q.h for q in p[n]) + 14 for n, _ in LINHAS]
    H = sum(alturas)
    cv = Canvas(W, H)
    pato = load_png(caminho_pato)
    y0 = 0
    for (n, chao), alt in zip(LINHAS, alturas):
        _faixa(cv, y0, alt, chao)
        base = y0 + alt - 6
        _pato(cv, pato, y0, base)
        x = 44
        for q in p[n]:
            cv.blit(q, x, base - q.h + 1)
            x += q.w + 8
        y0 += alt
    big = Canvas(W * ESCALA, H * ESCALA)
    big.blit(cv, 0, 0, ESCALA)
    big.save(caminho)


def folha(p, arte, out):
    _folha_png(p, os.path.join(arte, "pato_parado.png"), os.path.join(out, "inimigos.png"))
    bg = FUNDO_GIF
    save_gif(os.path.join(out, "raposa.gif"), p["raposa"], delay_cs=4, scale=6, bg=bg)
    save_gif(os.path.join(out, "gaviaozinho.gif"), p["gaviaozinho"][:16], delay_cs=5, scale=6, bg=bg)
    save_gif(os.path.join(out, "aguia.gif"), p["aguia"][:16], delay_cs=6, scale=6, bg=bg)
    save_gif(os.path.join(out, "jacare.gif"), p["jacare"], delay_cs=6, scale=6, bg=bg)
    save_gif(os.path.join(out, "gaviaozinho_grito.gif"), grito16(gaviaozinho), delay_cs=5, scale=6, bg=bg)
    save_gif(os.path.join(out, "aguia_grito.gif"), grito16(aguia), delay_cs=5, scale=6, bg=bg)
