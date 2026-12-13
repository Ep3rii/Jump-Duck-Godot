"""Mapa ascii da fase 1 longa (terreno e letras dos objetos), para conferir no terminal."""
from fase1_longa_partes.dados import (ANIMAIS, CAIXAS, CHECKPOINTS, COLS, DICAS, FLORES, INIMIGOS,
                                      MECANICAS, PLAYER, ROWS, SAIDA, VIDAS, T)
from fase1_longa_partes.conferencia import celulas_do_lago


def _celula(q):
    """Celula da letra de um objeto com o pe em (x, y)."""
    x, y = q
    return (int(x // T), int((y - 1) // T))


def _marcas():
    marcas = {q: "~" for q in celulas_do_lago()}
    for lista, ch in ((FLORES, "*"), (CHECKPOINTS, "C"), (VIDAS, "V")):
        for nome, x, y in lista:
            marcas[_celula((x, y))] = ch
    for nome, x, y, _ in CAIXAS:
        marcas[_celula((x, y))] = "b"
    for nome, x, y, _ in DICAS:
        marcas[_celula((x, y))] = "?"
    for nome, cena, x, y in INIMIGOS:
        marcas[_celula((x, y))] = "R" if cena == "raposa" else "A"
    for nome, _, x, y, _, _ in ANIMAIS:
        marcas[_celula((x, y))] = "a"
    for nome, x, y, extra in MECANICAS:
        for j in range(extra["tiles_h"]):
            marcas.setdefault((int(x // T), int(y // T) - 1 - j), "|")
    marcas[_celula(SAIDA)] = "S"
    marcas[_celula(PLAYER)] = "P"
    return marcas


def _letra(q, marcas, cells):
    if q in marcas:
        return marcas[q]
    return "#" if q in cells else "."


def mapa(cells, c0=0, c1=COLS - 1):
    marcas = _marcas()
    out = []
    for y in range(ROWS):
        linha = "".join(_letra((x, y), marcas, cells) for x in range(c0, c1 + 1))
        out.append("%3d %s" % (y, linha))
    return "\n".join(out)
