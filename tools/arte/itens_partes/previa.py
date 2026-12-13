"""Previa em tools/arte/saida/: itens.png (lado a lado com o pato, 6x) e flor.gif."""
import os
from itertools import product

from estilo import P
from pixelkit.canvas import Canvas
from pixelkit.gif import save_gif
from pixelkit.leitura import load_png
from pixelkit.paleta import hexc

ESCALA_DA_FOLHA = 6
ORDEM_DA_FOLHA = ["flor", "coracao", "estrela", "estrela_mini", "chave", "caixa", "feno"]


def folha(p, arte, out):
    """arte: pasta assets/sprites/arte (le o pato_parado.png); out: pasta das previas."""
    ordem = ORDEM_DA_FOLHA
    W = sum(p[n].w for n in ordem) + 12 * (len(ordem) + 1) + 44
    H = 32 + 24
    cv = Canvas(W, H)
    for y, x in product(range(H), range(W)):
        cv.px[y][x] = hexc("76c2f6") if y < H - 10 else P["folha_sombra"]
    x = 12
    _cola_pato(cv, load_png(os.path.join(arte, "pato_parado.png")), x, H - 10 - 31)
    x += 44
    for n in ordem:
        cv.blit(p[n], x, H - 10 - 31)
        x += p[n].w + 12
    big = Canvas(W * ESCALA_DA_FOLHA, H * ESCALA_DA_FOLHA)
    big.blit(cv, 0, 0, ESCALA_DA_FOLHA)
    big.save(os.path.join(out, "itens.png"))
    _gif_da_flor(p["flor"], out)


def _cola_pato(cv, pato, ox, oy):
    """O pato gravado 4x volta para a grade de 32 (amostra o meio de cada bloco)."""
    for yy, xx in product(range(32), range(32)):
        c = pato.px[yy * 4 + 1][xx * 4 + 1]
        if c is not None:
            cv.px[oy + yy][ox + xx] = c


def _gif_da_flor(tira_da_flor, out):
    quadros = []
    for i in range(4):
        q = Canvas(32, 32)
        for yy, xx in product(range(32), range(32)):
            q.px[yy][xx] = tira_da_flor.px[yy][i * 32 + xx]
        quadros.append(q)
    save_gif(os.path.join(out, "flor.gif"), quadros, delay_cs=20, scale=8, bg=(118, 194, 246))
