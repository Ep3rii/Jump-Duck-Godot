"""Cerca do cenario: trecho de 32 px (1 bloco) com um mourao no meio."""
from itertools import product

from estilo import Desenho, P


def _desenho_cerca(tipo):
    d = Desenho(32, 48)
    # nas pontas a tabua acaba DENTRO do mourao (11..21): toco para fora vira so contorno em 16
    x0 = 0 if tipo != "esq" else 12
    x1 = 32 if tipo != "dir" else 20
    for y in (15, 31):
        d.rect(x0, y, x1 - x0, 8, P["madeira"], "tabua")
        d.rect(x0, y + 1, x1 - x0, 2, P["madeira_luz"], None, so=["tabua"])
        d.rect(x0, y + 5, x1 - x0, 2, P["madeira_sombra"], None, so=["tabua"])
    d.poli([(11, 6), (16, 1), (21, 6), (21, 48), (11, 48)], P["madeira"], "mourao")
    d.sombra("mourao", P["madeira_sombra"], dx=3, dy=0)
    d.luz("mourao", P["madeira_luz"], dx=3, dy=0)
    return d


def _cheio(cv, tipo, x, y):
    """Pixel ocupado; alem das beiradas a tabua continua (menos na ponta que fecha)."""
    if x < 0:
        return tipo != "esq"
    if x >= 32:
        return tipo != "dir"
    return 0 <= y < 48 and cv.px[y][x] is not None


def _eh_borda(cv, tipo, x, y):
    if not (_cheio(cv, tipo, x - 1, y) and _cheio(cv, tipo, x + 1, y) and _cheio(cv, tipo, x, y - 1)
            and (y == 47 or _cheio(cv, tipo, x, y + 1))):
        return True
    return cv.part[y][x] == "mourao" and any(
        0 <= x + dx < 32 and cv.part[y][x + dx] == "tabua" for dx in (-1, 1))


def cerca(tipo="meio"):
    """Trecho de 32 px (1 bloco) com um mourao no meio. tipo: 'esq', 'meio', 'dir' (as pontas
    fecham as tabuas)."""
    d = _desenho_cerca(tipo)
    cv = d.cv
    esc = P["contorno_madeira"]
    borda = [(x, y) for y, x in product(range(48), range(32))
             if cv.px[y][x] is not None and _eh_borda(cv, tipo, x, y)]
    for x, y in borda:
        cv.px[y][x] = esc
    for x in range(11, 22):  # a base do mourao tambem fecha (apoia na borda do chao)
        if cv.px[47][x] is not None:
            cv.px[47][x] = esc
    return d
