"""Previa do cenario.py: uma tela do jogo (384x216 px do jogo = 768x432 da grade) com as pecas
e o pato, gravada ampliada em saida/cenario_escala.png."""
import os
from itertools import product

from cenario_partes.moinho import MOINHO_CUBO
from cenario_partes.moinho_pas import PAS_QUADRO
from pixelkit.canvas import Canvas
from pixelkit.leitura import load_png
from pixelkit.paleta import hexc

LARGURA_TELA, ALTURA_TELA = 768, 432


def bloco32(sheet, idx):
    """Bloco do tileset (128 px) reduzido para a grade (32)."""
    t = Canvas(32, 32)
    tx, ty = idx % 4, idx // 4
    for y, x in product(range(32), range(32)):
        t.px[y][x] = sheet.px[ty * 128 + y * 4 + 1][tx * 128 + x * 4 + 1]
    return t


def pato32(arte_dir):
    src = load_png(os.path.join(arte_dir, "pato_parado.png"))
    t = Canvas(32, 32)
    for y, x in product(range(32), range(32)):
        t.px[y][x] = src.px[y * 4 + 1][x * 4 + 1]
    return t


def _ceu_e_chao(cv, chao, arte_dir):
    ceu = hexc("6cbcf5")
    for y, x in product(range(ALTURA_TELA), range(LARGURA_TELA)):
        cv.px[y][x] = ceu
    sheet = load_png(os.path.join(arte_dir, "tileset_grama.png"))
    tops = [16, 5, 17, 5, 18, 5, 19, 5]
    for i in range(LARGURA_TELA // 32):
        cv.blit(bloco32(sheet, tops[i % len(tops)]), i * 32, chao)
        cv.blit(bloco32(sheet, 13), i * 32, chao + 32)


def _poe(cv, p, chao, nome, x, dy=0, quadro=None, fw=None):
    """Poe a peca com o contorno de baixo em cima da borda do chao (como o pe do pato)."""
    src = p[nome]
    if quadro is not None:
        sub = Canvas(fw, src.h)
        for yy, xx in product(range(src.h), range(fw)):
            sub.px[yy][xx] = src.px[yy][quadro * fw + xx]
        src = sub
    cv.blit(src, x, chao - src.h + 1 + dy)


def _pas_no_moinho(cv, p, chao):
    cx, cy = 16 + MOINHO_CUBO[0], chao - 240 + 1 + MOINHO_CUBO[1]
    pas = p["moinho_pas"]
    for yy, xx in product(range(PAS_QUADRO), range(PAS_QUADRO)):
        c = pas.px[yy][2 * PAS_QUADRO + xx]
        if c is not None:
            cv.set(cx - PAS_QUADRO // 2 + xx, cy - PAS_QUADRO // 2 + yy, c)


def previa(p, arte_dir, out_dir):
    """Uma tela do jogo (384x216 px do jogo = 768x432 da grade) com as pecas e o pato."""
    W, H = LARGURA_TELA, ALTURA_TELA
    cv = Canvas(W, H)
    chao = H - 64
    _ceu_e_chao(cv, chao, arte_dir)
    _poe(cv, p, chao, "moinho_corpo", 16)
    _pas_no_moinho(cv, p, chao)
    for nome, x in (("celeiro", 196), ("arvore_tronco", 520), ("arvore_copa", 520),
                    ("arvore_jovem_tronco", 668), ("arvore_jovem_copa", 668), ("arbusto", 420)):
        _poe(cv, p, chao, nome, x)
    for i, q in enumerate([0, 1, 1, 2]):
        _poe(cv, p, chao, "cerca", 432 + 64 + i * 32 - 80 + 64, 0, q, 32)
    cv.blit(pato32(arte_dir), 372, chao - 31)
    cv.blit(pato32(arte_dir), 640, chao - 31)
    big = Canvas(W * 2, H * 2)
    big.blit(cv, 0, 0, 2)
    big.save(os.path.join(out_dir, "cenario_escala.png"))
