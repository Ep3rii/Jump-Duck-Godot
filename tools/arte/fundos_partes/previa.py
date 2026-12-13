"""Previas de conferencia gravadas em tools/arte/saida/ (fora de assets/)."""
import os
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc
from fundos_partes.grade import G
from fundos_partes.interior import REJUNTE


def folha(p, out):
    """Folha de conferencia com todas as pecas (fundo azul do ceu)."""
    W, H = 1100, 1010
    cv = Canvas(W, H)
    ceu = hexc("76c2f6")
    for y, x in product(range(H), range(W)):
        cv.px[y][x] = ceu
    cv.blit(p["montanhas"], 20, 20)
    cv.blit(p["colinas_longe"], 20, 290)
    cv.blit(p["colinas_perto"], 20, 480)
    x = 20
    for nome in ("nuvem_grande", "nuvem_media", "nuvem_pequena", "sol", "lua"):
        cv.blit(p[nome], x, 650)
        x += p[nome].w + 16
    x = 720
    for nome in ("torre_longe", "torre_media", "torre_perto"):
        cv.blit(p[nome], x, 990 - p[nome].h)
        x += p[nome].w + 20
    _interior(cv, p)
    cv.save(os.path.join(out, "fundos_pecas.png"))


def _interior(cv, p):
    """Canto de dentro da torre: parede, janela com ceu rosado atras, tocha, coluna, bandeira."""
    for yy, xx in product(range(760, 1000), range(20, 700)):
        cv.px[yy][xx] = REJUNTE
    for i in range(5):
        cv.blit(p["parede"], 24 + i * 128, 764)
        if 764 + 128 < 990:
            cv.blit(p["parede"], 24 + i * 128, 764 + 128)
    for yy, xx in product(range(772, 872), range(110, 160)):
        cv.px[yy][xx] = hexc("e0718f")
    cv.blit(p["janela"], 98, 770)
    cv.blit(p["tocha"], 220, 800)
    cv.blit(p["coluna"], 380, 764)
    cv.blit(p["coluna"], 380, 764 + 100)
    cv.blit(p["bandeira"], 480, 790)


def composicao(p, out):
    """Conferencia das camadas como no jogo (parallax.gd, hora 'Dia'): ceu em faixas, montanhas,
    colinas_longe e colinas_perto empilhadas pela base (56, 54 e 22 px acima da base da tela),
    ja no resultado final 16x16. Grava tools/arte/saida/comp_colinas2.png (escala 3)."""
    from previa16 import final16  # so aqui: o previa16 importa os geradores
    W, H = G, 216
    cv = Canvas(W, H)
    ceu = ["0099db", "0099db", "0099db", "2ce8f5", "c0cbdc"]
    faixas = [0.0, 0.24, 0.44, 0.6, 0.74, 1.0]
    for i, c in enumerate(ceu):
        for y, x in product(range(int(H * faixas[i]), int(H * faixas[i + 1])), range(W)):
            cv.px[y][x] = hexc(c)
    for nome, acima in (("montanhas", 56), ("colinas_longe", 54), ("colinas_perto", 22)):
        _empilha(cv, final16("fundo/%s.png" % nome, p[nome]), H - acima)
    big = Canvas(W * 3, H * 3)
    big.blit(cv, 0, 0, 3)
    big.save(os.path.join(out, "comp_colinas2.png"))  # fora de assets/: grava como esta


def _empilha(cv, im, base):
    cv.blit(im, 0, base - im.h)
    for y, x in product(range(base, cv.h), range(cv.w)):  # abaixo da tira, a cor da ultima linha (como no jogo)
        c = im.px[im.h - 1][x]
        if c is not None:
            cv.px[y][x] = c
