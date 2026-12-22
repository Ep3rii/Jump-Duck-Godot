"""Mapa ascii do Caminho (terreno e letras dos objetos), para conferir no terminal."""
from itertools import product

from caminho_longo_partes.objetos import (ANIMAIS, CAIXAS, CHECKPOINTS, FLORES, INIMIGOS, VIDAS)
from caminho_longo_partes.relevo import (LAGOS, PLATAFORMAS, ROWS, altura_em, linha)


def _marca(marcas, letra, coluna, altura=None):
    altura = altura_em(coluna) if altura is None else altura
    marcas[(coluna, linha(altura) - 1)] = letra


def _marca_lago(marcas, c0, c1, altura):
    for x, i in product(range(c0, c1 + 1), range(3)):
        marcas[(x, linha(altura) + i)] = "~"


def _marcas():
    marcas = {}
    for _, c0, c1, altura, _ in LAGOS:
        _marca_lago(marcas, c0, c1, altura)
    for _, coluna, altura, (dx, sobe), _ in PLATAFORMAS:
        for i in range(3):
            marcas[(coluna + dx + i, linha(altura + sobe))] = "-"
            marcas[(coluna + i, linha(altura))] = "="
    for letra, lista in (("*", FLORES), ("V", VIDAS)):
        for _, coluna, altura in lista:
            _marca(marcas, letra, coluna, altura)
    for letra, lista in (("b", CAIXAS), ("C", CHECKPOINTS)):
        for _, coluna in lista:
            _marca(marcas, letra, coluna)
    for _, cena, coluna, altura in INIMIGOS:
        _marca(marcas, cena[0].upper(), coluna, altura)
    for animal in ANIMAIS:
        _marca(marcas, "a", animal[2])
    return marcas


def mapa(celulas, c0, c1):
    marcas = _marcas()
    linhas = []
    for y in range(ROWS):
        texto = "".join(marcas.get((x, y), "#" if (x, y) in celulas else ".") for x in range(c0, c1 + 1))
        linhas.append("%3d %s" % (y, texto))
    return "\n".join(linhas)
