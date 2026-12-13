"""Coruja da torre (16x16) que da dicas, como os bichos da fazenda: de frente, com a cabeca virada
um pouco para a DIREITA (o jogo espelha), garras na linha 14 (o contorno na 15). Pivo: (8, 15),
meio da largura na ultima linha, igual aos bichos de animal.gd.

Partes na grade: corpo (c), asas (w), peito (b) com riscas (r), cabeca (c), disco do rosto (F),
tufos das orelhas (e), olhos grandes (y iris, p pupila, l palpebra), bico (k; m aberto), garras (f).
Tiras: parado 0-15 (respira, pisca devagar, vira a cabeca para um lado e para o outro, mexe os
tufos) e fala 16-31 (bico abre e fecha, cabeca balanca, asas se ajeitam)."""
import math

from revisao_09_bichos_partes.grade import desenha
from revisao_40_ideias_partes.formas import elipse, fecha, nova, ponto

LADO = 16
PIVO = (8, 15)
CORUJA_CORES = {
    "c": ("c28569", "b86f50", "733e39"), "w": ("b86f50", "733e39", "733e39"),
    "b": ("ead4aa", "e4a672", "c28569"), "r": "b86f50", "F": ("ead4aa", "ead4aa", "e4a672"),
    "e": "733e39", "y": "feae34", "p": "181425", "l": "b86f50", "k": "8b9bb4", "m": "a22633",
    "f": "feae34",
}


def _corpo(g, resp, asa):
    ry = 3.6 + 0.3 * resp
    elipse(g, 8.0, 13.4 - ry, 4.4, ry, "c")
    elipse(g, 8.0, 14.2 - ry * 0.8, 2.6, ry * 0.75, "b")
    for x, y in ((7, 10), (9, 11), (7, 12), (9, 9)):      # riscas do peito
        ponto(g, x, y, "r", so_cheio=True)
    for lado, ab in ((-1, asa[0]), (1, asa[1])):          # asas: ab 0 coladas, 1 abrindo
        elipse(g, 8.0 + lado * (3.9 + 0.8 * ab), 10.2 - 0.6 * ab, 1.5, 3.0 - 0.4 * ab, "w")
    for x in (5, 6, 9, 10):                               # garras no poleiro
        ponto(g, x, 14, "f")


def _cabeca(g, vira, hy, tufo):
    cx = 8.0 + 0.5 * vira
    elipse(g, cx, 5.4 + hy, 4.3, 3.3, "c")
    for lado in (-1, 1):                                  # tufos das orelhas
        bx = cx + lado * 3.0
        ponto(g, bx, 2 + hy, "e")
        ponto(g, bx + lado * (1 if tufo else 0), 1 + hy, "e")
    for lado in (-1, 1):                                  # disco do rosto: dois circulos
        elipse(g, cx + vira * 0.8 + lado * 1.9, 5.6 + hy, 1.9 - 0.3 * vira * lado, 1.9, "F")


def _olhos(g, vira, hy, olho, olhar):
    cx = int(8 + vira)
    y0 = int(5 + hy)
    for ex in (cx - 3, cx + 1):
        if olho == "fechado":
            ponto(g, ex, y0 + 1, "l")
            ponto(g, ex + 1, y0 + 1, "l")
            continue
        ponto(g, ex, y0, "l" if olho == "meio" else "y")
        ponto(g, ex + 1, y0, "l" if olho == "meio" else "y")
        ponto(g, ex, y0 + 1, "p" if olhar < 0 else "y")
        ponto(g, ex + 1, y0 + 1, "p" if olhar >= 0 else "y")


def _bico(g, vira, hy, bico):
    bx = int(7.5 + vira)
    y0 = int(6 + hy)
    ponto(g, bx, y0, "k")
    ponto(g, bx, y0 + 1, "m" if bico else "k")
    if bico >= 2:
        ponto(g, bx, y0 + 2, "k")


def coruja(resp=0.0, vira=0, hy=0, olho="aberto", olhar=1, bico=0, asa=(0, 0), tufo=False):
    """resp -1..1, vira -1..1 (cabeca para a esquerda/direita), hy cabeca sobe/abaixa, olho
    aberto/meio/fechado, olhar 1 direita / -1 esquerda, bico 0..2, asa = abertura (esq, dir)."""
    g = nova(LADO, LADO)
    _corpo(g, resp, asa)
    _cabeca(g, vira, hy, tufo)
    _olhos(g, vira, hy, olho, olhar)
    _bico(g, vira, hy, bico)
    g[15] = ["."] * LADO
    return desenha(fecha(g), CORUJA_CORES)


PARADO = [  # (vira, olho, olhar, tufo, cabeca, asas): pisca, olha a direita, olha a esquerda
    (0, "aberto", 1, False, 0, (0, 0)), (0, "meio", 1, False, 0, (0, 0)),
    (0, "fechado", 1, False, 0, (0, 0)), (0, "meio", 1, False, 1, (0, 0)),
    (0, "aberto", 1, True, 0, (0, 0)), (1, "aberto", 1, True, 0, (0, 0)),
    (1, "aberto", 1, False, 0, (0, 1)), (1, "meio", 1, False, 0, (0, 1)),
    (1, "aberto", 1, False, 1, (0, 0)), (0, "aberto", -1, False, 0, (0, 0)),
    (-1, "aberto", -1, False, 0, (0, 0)), (-1, "aberto", -1, True, 0, (1, 0)),
    (-1, "meio", -1, False, 0, (1, 0)), (-1, "aberto", -1, False, 1, (0, 0)),
    (0, "aberto", -1, True, 0, (0, 0)), (0, "aberto", 1, False, 0, (1, 1))]


def coruja_parado():
    return [coruja(resp=math.sin(2 * math.pi * i / 16.0), vira=vira, olho=olho, olhar=olhar,
                   tufo=tufo, hy=hy, asa=asa)
            for i, (vira, olho, olhar, tufo, hy, asa) in enumerate(PARADO)]


FALA = [  # (bico, cabeca, vira, asas)
    (0, 0, 0, (0, 0)), (1, 0, 0, (0, 0)), (2, -1, 0, (0, 1)), (1, -1, 1, (0, 1)),
    (0, 0, 1, (0, 0)), (2, 0, 1, (1, 0)), (2, -1, 1, (1, 1)), (1, 0, 0, (1, 1)),
    (0, 0, 0, (0, 1)), (1, -1, -1, (0, 0)), (2, -1, -1, (0, 0)), (1, 0, -1, (1, 0)),
    (0, 1, 0, (0, 0)), (2, 0, 0, (1, 1)), (1, 0, 0, (0, 1)), (0, 0, 1, (1, 0))]


def coruja_fala():
    return [coruja(resp=0.5 * math.sin(2 * math.pi * i / 8.0), bico=bico, hy=hy, vira=vira,
                   asa=asa, olhar=vira if vira else 1) for i, (bico, hy, vira, asa) in enumerate(FALA)]
