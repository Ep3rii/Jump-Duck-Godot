"""Chapeu de explorador verde (10x6, quadro unico) que o pato ganha de premio: copa arredondada,
fita marrom e aba larga; contorno 3e2731 de 1 px ja dentro dos 10x6, luz de cima/esquerda.
Ponto de apoio: (5, 5), o pixel de baixo do meio (linha do contorno da aba; o meio cai entre as
colunas 4 e 5, fica a da direita). O jogo desenha o chapeu com o canto em
(topo_da_cabeca.x - 5, topo_da_cabeca.y - 5): a ultima linha (contorno) cobre a linha de cima
do contorno da cabeca do pato."""
from animais_partes.mapa import cor_rgba
from pixelkit.canvas import Canvas
from pixelkit.contorno import CONTORNO

LARGURA, ALTURA = 10, 6
APOIO = (5, 5)
CHAPEU = [
    "..######..",
    ".#lggggd#.",
    ".#lgggdd#.",
    ".#ffffff#.",
    "#lggggggd#",
    ".########.",
]
CHAPEU_CORES = {"#": CONTORNO, "l": "63c74d", "g": "3e8948", "d": "265c42", "f": "733e39"}


def chapeu():
    assert len(CHAPEU) == ALTURA and all(len(r) == LARGURA for r in CHAPEU), CHAPEU
    cv = Canvas(LARGURA, ALTURA)
    celulas = [(x, y, ch) for y, linha in enumerate(CHAPEU) for x, ch in enumerate(linha) if ch != "."]
    for x, y, ch in celulas:
        cv.px[y][x] = cor_rgba(CHAPEU_CORES[ch])
    return cv
