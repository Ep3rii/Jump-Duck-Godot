"""Previa do lote 2: folha com cada bloco numa linha (16 quadros), ampliada 4x, fundo do ceu, e
um GIF por bloco."""
import os

from pixelkit.canvas import Canvas
from pixelkit.gif import save_gif
from pixelkit.paleta import hexc
from revisao_02_inimigos_partes.catalogo import BLOCOS
from revisao_02_inimigos_partes.grade import pixels, salva_png

ESCALA, ESPACO = 4, 3
CEU, CEU_CLARO = hexc("76c2f6"), hexc("8bd0f8")
FUNDO_GIF = (118, 194, 246)


def _folha(linhas):
    W = max(sum(q.w + ESPACO for q in ln) for ln in linhas) + ESPACO
    H = sum(ln[0].h + ESPACO for ln in linhas) + ESPACO
    cv = Canvas(W, H)
    for y, x in pixels(cv):
        cv.px[y][x] = CEU if (y // 4) % 2 else CEU_CLARO
    y = ESPACO
    for ln in linhas:
        x = ESPACO
        for q in ln:
            cv.blit(q, x, y)
            x += q.w + ESPACO
        y += ln[0].h + ESPACO
    big = Canvas(W * ESCALA, H * ESCALA)
    big.blit(cv, 0, 0, ESCALA)
    return big


def previa(p, out):
    linhas = [p[nome][ini:ini + 16] for nome, blocos in BLOCOS.items() for ini, _ in blocos]
    salva_png(_folha(linhas), os.path.join(out, "revisao_02.png"))
    for nome, blocos in BLOCOS.items():
        for ini, rot in blocos:
            save_gif(os.path.join(out, "revisao_02_%s_%s.gif" % (nome, rot)), p[nome][ini:ini + 16],
                     delay_cs=6, scale=6, bg=FUNDO_GIF)
