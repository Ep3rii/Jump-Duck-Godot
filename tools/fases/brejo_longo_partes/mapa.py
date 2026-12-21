"""Mapa ascii do Brejo (terreno, agua e letras dos objetos), para conferir no terminal."""
from itertools import product

from brejo_longo_partes.objetos import CAIXAS, CHECKPOINTS, FLORES, INIMIGOS, VIDAS
from brejo_longo_partes.relevo import (BASE, LAGOS, MANGUES, PASSARELAS, PODRES, ROWS, TRONCOS, altura_em, linha)


def _marca_agua_e_mecanicas(marcas):
    for _, c0, c1 in LAGOS:
        marcas.update({q: "~" for q in product(range(c0, c1 + 1), range(BASE, linha(altura_em(c0))))})
    for _, coluna, afundados, tronco in MANGUES:
        marcas.update({q: "M" for q in product((coluna, coluna + 1), range(BASE - (tronco or BASE), BASE + afundados))})
    for _, coluna, largura in TRONCOS:
        marcas.update({(coluna + i, BASE - 1): "T" for i in range(largura)})
    for _, coluna, largura, altura, _ in PASSARELAS:
        marcas.update({(coluna + i, linha(altura)): "=" for i in range(largura)})
    for _, coluna, altura in PODRES:
        marcas.update({(coluna + i, linha(altura)): "-" for i in range(2)})


def _marca_objetos(marcas):
    objetos = [("*",) + flor[1:] for flor in FLORES] + [("V",) + vida[1:] for vida in VIDAS]
    objetos += [("b", coluna, None) for _, coluna in CAIXAS] + [("C", coluna, None) for _, coluna in CHECKPOINTS]
    objetos += [(cena[0].upper(), coluna, altura) for _, cena, coluna, altura in INIMIGOS]
    for letra, coluna, altura in objetos:
        marcas[(coluna, linha(altura_em(coluna) if altura is None else altura) - 1)] = letra


def mapa(celulas, c0, c1):
    marcas = {}
    _marca_agua_e_mecanicas(marcas)
    marcas.update({q: "#" for q in celulas})
    _marca_objetos(marcas)
    return "\n".join("%3d %s" % (y, "".join(marcas.get((x, y), ".") for x in range(c0, c1 + 1)))
                     for y in range(ROWS))
