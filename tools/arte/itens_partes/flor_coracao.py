"""Flor vermelha balancando (desenhada em 16x16) e o coracao original refeito."""
import math
import os

from estilo import Desenho
from itens_partes.cores import (F_CONT, F_PET, F_PET_L, F_PET_S, F_VERDE, F_VERDE_ESC,
                                F_VERDE_L, celulas)
from itens_partes.refazer import refazer
from objetos_partes.desenho_16 import x2
from pixelkit.leitura import load_png

CABECA_DA_FLOR = [".OOOO.",
                  "OLLRRO",
                  "OLRRSO",
                  "ORRSSO",
                  ".OSSO.",
                  ".gGGg."]
CORES_DA_CABECA = {"O": F_CONT, "L": F_PET_L, "R": F_PET, "S": F_PET_S, "G": F_VERDE, "g": F_VERDE_ESC}
FOLHAS_DA_FLOR = ((4, 10, F_VERDE_L), (5, 10, F_VERDE_L), (5, 11, F_VERDE), (6, 11, F_VERDE),
                  (9, 11, F_VERDE_L), (10, 11, F_VERDE_L), (8, 12, F_VERDE), (9, 12, F_VERDE))


def flor(quadro):
    """Rosa desenhada direto em 16x16 (cores da Endesga 32), entregue 2x para o reduz2 so amostrar.
    16 quadros: a cabeca inteira (petalas + calice) balanca como um bloco, dx = -1/0/+1 seguindo um
    seno, e sobe 1 px nos dois extremos do balanco (esquerda e direita, simetrico); o caule e
    reto, continuo e sem contorno preto."""
    d = Desenho(16, 16)
    s = math.sin(2 * math.pi * quadro / 16.0)
    dx = int(round(s))
    dy = -1 if abs(s) > 0.5 else 0
    # caule de 1 px (#3e8948); a metade de cima acompanha a cabeca no maximo 1 px
    for y in range(8 + dy, 15):
        d.cv.set(7 + (dx if y < 10 else 0), y, F_VERDE)
    # folhas encostadas no caule
    for (x, y, c) in FOLHAS_DA_FLOR:
        d.cv.set(x, y, c)
    for i, j, ch in celulas(CABECA_DA_FLOR):
        if ch != ".":
            d.cv.set(5 + i + dx, 2 + j + dy, CORES_DA_CABECA[ch])
    d.cv.set(7 + dx, 7 + dy, F_VERDE_L)
    return x2(d.cv)


def coracao(originais, cheio=True):
    """O coracao original: ele ja esta na grade da arte (32x32 desenhado pela metade).
    originais: pasta dos sprites originais do GameMaker (tools/arte/originais)."""
    nome = "spr_vidaCheia.png" if cheio else "spr_vidaVazia.png"
    return refazer(load_png(os.path.join(originais, nome)), 0, 32, 32, (255, 255, 255), escala=1)
