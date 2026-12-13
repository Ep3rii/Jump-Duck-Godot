"""Estrela de resultado (cheia e vazia, contorno 3e2731) e a estrela_ganha (enche, flash,
faiscas e assenta no desenho de estrela.png quadro 0)."""
from revisao_03_itens_partes.cores import AMAR, AMAR_S, BRANCO, CINZA, CINZA_S, CONT
from revisao_03_itens_partes.quadros import copia, cruz
from torre_rei_partes.mascaras import V4, pinta, vazio

FORMA_ESTRELA = ["................",
                 ".......OO.......",
                 "......OYYO......",
                 "......OYYO......",
                 ".....OYYYYO.....",
                 "OOOOOOYYYYOOOOOO",
                 "OYYYYYYYYYYYYYYO",
                 ".OYYYYYYYYYYYYO.",
                 "..OYYYYYYYYYYO..",
                 "...OYYYYYYYYO...",
                 "...OYYYYYYYYO...",
                 "..OYYYYOOYYYYO..",
                 "..OYYYO..OYYYO..",
                 ".OYYYO....OYYYO.",
                 ".OOOO......OOOO.",
                 "................"]
MIOLO_E = {(x, y) for y, l in enumerate(FORMA_ESTRELA) for x, ch in enumerate(l) if ch == "Y"}
ANEL_E = {(x, y) for y, l in enumerate(FORMA_ESTRELA) for x, ch in enumerate(l) if ch == "O"}


def _sombra_estrela(x, y):
    f = FORMA_ESTRELA
    if y < 7 or (x, y) in ((3, 13), (12, 13)):
        return False
    return f[y][x + 1] == "O" or (f[y + 1][x] == "O" and (x >= 7 or y >= 13))


def estrela(cheia=True):
    """A estrela de resultado (o mesmo desenho de antes), contorno 3e2731 nas duas versoes."""
    if cheia:
        cor, luz, sombra = AMAR, BRANCO, AMAR_S
    else:
        cor, luz, sombra = CINZA, CINZA, CINZA_S
    qd = vazio(16, 16)
    pinta(qd, ANEL_E, CONT)
    for (x, y) in MIOLO_E:
        qd[y][x] = sombra if _sombra_estrela(x, y) else cor
    pinta(qd, ((7, 2), (7, 3), (6, 6)), luz)
    return qd


def estrela_ganha():
    cheia, oca = estrela(True), estrela(False)
    qs = [copia(oca)]
    ys = sorted({y for (_, y) in MIOLO_E})
    y0, y1 = ys[0], ys[-1]
    for i in range(1, 9):                      # enche de baixo para cima em 8 passos
        nivel = y1 + 1 - round(i * (y1 - y0 + 1) / 8.0)
        qs.append(_enchendo(cheia, oca, nivel, i))
    qd = copia(cheia)                          # flash
    for (x, y) in MIOLO_E:
        qd[y][x] = BRANCO
    pinta(qd, ((0, 0), (15, 0)), AMAR)
    qs.append(qd)
    qd = copia(cheia)                          # o flash recolhe para o meio
    for (x, y) in MIOLO_E:
        if all((x + dx, y + dy) in MIOLO_E for dx, dy in V4) and abs(x - 7.5) + abs(y - 8) < 4:
            qd[y][x] = BRANCO
    cruz(qd, 2, 2, 1, BRANCO, AMAR, so_vazio=True)
    cruz(qd, 13, 2, 1, BRANCO, AMAR, so_vazio=True)
    qs.append(qd)
    return qs + _assentando(cheia)


def _enchendo(cheia, oca, nivel, i):
    qd = copia(oca)
    for (x, y) in MIOLO_E:
        if y >= nivel:
            qd[y][x] = cheia[y][x]
        if y == nivel or (i == 8 and y < nivel + 3):
            qd[y][x] = BRANCO if (x + i) % 3 == 0 or i == 8 else AMAR
    return qd


def _assentando(cheia):
    """Faiscas indo para os cantos e o brilho escorrendo pela ponta direita."""
    qs = []
    qd = copia(cheia)
    cruz(qd, 1, 1, 1, BRANCO, AMAR_S, so_vazio=True)
    cruz(qd, 14, 1, 1, BRANCO, AMAR_S, so_vazio=True)
    cruz(qd, 7, 14, 1, AMAR, AMAR_S, so_vazio=True)
    qs.append(qd)
    qd = copia(cheia)
    pinta(qd, ((0, 0), (15, 0), (7, 15), (8, 15)), AMAR_S)
    pinta(qd, ((8, 4), (9, 5)), BRANCO)
    qs.append(qd)
    qd = copia(cheia)
    pinta(qd, ((11, 6), (12, 6)), BRANCO)
    qs.append(qd)
    qd = copia(cheia)
    pinta(qd, ((13, 6),), BRANCO)
    qs.append(qd)
    qs.append(copia(cheia))
    return qs
