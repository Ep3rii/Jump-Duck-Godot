"""Mapa ascii de uma fase longa do brejo (terreno, agua e letras dos objetos), para o terminal."""
from itertools import product

COLUNAS_POR_FAIXA = 110


def _marca_agua_e_mecanicas(marcas, relevo):
    base = relevo.BASE
    for _, c0, c1 in relevo.LAGOS:
        marcas.update({q: "~" for q in product(range(c0, c1 + 1), range(base, relevo.linha(relevo.altura_em(c0))))})
    for _, coluna, afundados, tronco in relevo.MANGUES:
        marcas.update({q: "M" for q in product((coluna, coluna + 1), range(base - (tronco or base), base + afundados))})
    for _, coluna, largura, *_ in relevo.TRONCOS:
        marcas.update({(coluna + i, base - 1): "T" for i in range(largura)})
    for _, coluna, largura, altura, _ in relevo.PASSARELAS:
        marcas.update({(coluna + i, relevo.linha(altura)): "=" for i in range(largura)})
    for _, coluna, altura, _ in relevo.QUE_CAEM:
        marcas.update({(coluna + i, relevo.linha(altura)): "-" for i in range(2)})


def _marca_objetos(marcas, relevo, objetos):
    letras = [("*",) + flor[1:] for flor in objetos.FLORES] + [("V",) + vida[1:] for vida in objetos.VIDAS]
    for letra, lista in (("b", objetos.CAIXAS), ("C", objetos.CHECKPOINTS)):
        letras += [(letra, coluna, altura[0] if altura else None) for _, coluna, *altura in lista]
    letras += [(cena[0].upper(), coluna, altura) for _, cena, coluna, altura in objetos.INIMIGOS]
    for letra, coluna, altura in letras:
        marcas[(coluna, relevo.linha(relevo.altura_em(coluna) if altura is None else altura) - 1)] = letra


def mostra(celulas, relevo, objetos):
    marcas = {}
    _marca_agua_e_mecanicas(marcas, relevo)
    marcas.update({q: "#" for q in celulas})
    _marca_objetos(marcas, relevo, objetos)
    for c0 in range(0, relevo.COLS, COLUNAS_POR_FAIXA):
        print("colunas %d.." % c0)
        for y in range(relevo.ROWS):
            colunas = range(c0, min(relevo.COLS, c0 + COLUNAS_POR_FAIXA))
            print("%3d %s" % (y, "".join(marcas.get((x, y), ".") for x in colunas)))
