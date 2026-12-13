"""Imagens gravadas da rabada e da onda: tiras 1:1 do jogo e previas ampliadas em tools/arte/saida/."""
from itertools import product

from PIL import Image

FUNDO_PREVIA = (58, 68, 102, 255)
AGUA_PREVIA = (36, 90, 140, 255)
ESPACO = 2


def grava_tira(linhas, path):
    """PNG RGBA (alfa 0 ou 255): uma linha da imagem por linha de quadros."""
    w, h = linhas[0][0].w, linhas[0][0].h
    img = Image.new("RGBA", (w * len(linhas[0]), h * len(linhas)), (0, 0, 0, 0))
    px = img.load()
    for d, linha in enumerate(linhas):
        for q, cv in enumerate(linha):
            _cola(px, cv, q * w, d * h)
    img.save(path)


def _cola(px, cv, ox, oy, vazio=None):
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c is not None:
            px[ox + x, oy + y] = tuple(c[:3]) + (255,)
        elif vazio is not None:
            px[ox + x, oy + y] = vazio


def previa(linhas, path, escala, linha_dagua=None):
    """Quadros lado a lado com 2 px de espaco; abaixo de linha_dagua o vazio fica azul de agua."""
    w, h = linhas[0][0].w, linhas[0][0].h
    img = Image.new("RGBA", (len(linhas[0]) * (w + ESPACO), len(linhas) * (h + ESPACO)), FUNDO_PREVIA)
    px = img.load()
    for (d, linha), q in product(enumerate(linhas), range(len(linhas[0]))):
        ox, oy = q * (w + ESPACO), d * (h + ESPACO)
        _cola(px, linha[q], ox, oy)
        if linha_dagua is not None:
            _agua(px, linha[q], ox, oy, linha_dagua)
    img = img.resize((img.width * escala, img.height * escala), Image.NEAREST)
    img.save(path)


def _agua(px, cv, ox, oy, linha_dagua):
    for y, x in product(range(linha_dagua, cv.h), range(cv.w)):
        if cv.px[y][x] is None:
            px[ox + x, oy + y] = AGUA_PREVIA
