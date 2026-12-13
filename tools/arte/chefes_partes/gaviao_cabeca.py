"""Cabeca e olho do gaviao chefe, e as marcas de dano nas cores (apagadas, falha de penas)."""
from itertools import product

from chefes_partes.gaviao_cores import (G_APAGADO, G_APAGADO_LEVE, G_ASA, G_BARRIGA, G_BICO,
                                        G_BOCA, G_CONT, G_CORPO, G_LUZ, G_PELE, G_ROXO, G_ROXO_L)

OLHO_X = ((-1, -1), (2, -1), (0, 0), (1, 0), (0, 1), (1, 1), (-1, 2), (2, 2))


def _topete(nivel):
    """Topete arrepiado no alto da cabeca (cresce com o dano): (dx, altura) de cada fio."""
    if nivel < 3:
        return [(-6, 3), (-4, 4), (-2, 3)]
    if nivel < 4:
        return [(-6, 3), (-4, 4), (-2, 3), (0, 3)]
    return [(-7, 2), (-5, 4), (-3, 3), (-1, 4), (1, 2)]


def _bico(d, bx, by, nivel, bico_aberto):
    if bico_aberto:
        d.poli([(bx - 1, by - 1), (bx + 3, by - 1), (bx + 5, by + 2), (bx + 5, by + 5), (bx + 3, by + 4),
                (bx - 1, by + 3)], G_BICO, "bico")
        d.rect(bx - 1, by + 6, 4, 2, G_BICO, "bico")
        d.rect(bx - 1, by + 4, 3, 2, G_BOCA, "boca")
    elif nivel < 3:
        d.poli([(bx - 1, by - 1), (bx + 3, by - 1), (bx + 5, by + 2), (bx + 5, by + 7), (bx + 3, by + 6),
                (bx + 3, by + 5), (bx - 1, by + 5)], G_BICO, "bico")
    else:  # bico lascado: o gancho da ponta quebrou
        d.poli([(bx - 1, by - 1), (bx + 3, by - 1), (bx + 5, by + 2), (bx + 5, by + 4), (bx + 4, by + 5),
                (bx - 1, by + 5)], G_BICO, "bico")


def cabeca(d, hx, hy, nivel, bico_aberto=False):
    """Cabeca redonda olhando para a direita, face clara, bico em gancho. Devolve o olho."""
    d.elipse(hx, hy, 7.5, 7.0, G_CORPO, "cabeca")
    if nivel >= 1:
        for dx, h in _topete(nivel):
            d.rect(int(hx) + dx, int(hy - 7) - h + 1, 1, h, G_CORPO, "cabeca")
    d.rect(int(hx), int(hy) + 2, 6, 4, G_BARRIGA, None, so=["cabeca"])
    _bico(d, int(hx) + 7, int(hy) - 3, nivel, bico_aberto)
    return (int(hx) + 2, int(hy) - 3)


def _olho_roxo(cv, ex, ey, confere_borda):
    """Roxo em volta do olho inchado (mais claro embaixo). Sem confere_borda o indice negativo
    do Python da a volta no quadro, como sempre fez no olho aberto."""
    for y, x in product(range(ey - 2, ey + 4), range(ex - 2, ex + 4)):
        if confere_borda and not cv.inside(x, y):
            continue
        if cv.px[y][x] in (G_CORPO, G_BARRIGA, G_LUZ):
            cv.px[y][x] = G_ROXO_L if y >= ey + 2 else G_ROXO


def olho(cv, ex, ey, nivel):
    """Olho 2x2 (iris amarela atras, pupila escura na frente) com a sobrancelha brava. Com
    dano: olho inchado (roxo em volta, palpebra caida)."""
    if nivel >= 2:
        _olho_roxo(cv, ex, ey, False)
    cv.px[ey][ex] = cv.px[ey + 1][ex] = G_BICO
    cv.px[ey][ex + 1] = cv.px[ey + 1][ex + 1] = G_CONT
    for x, y in ((ex - 1, ey - 2), (ex, ey - 1), (ex + 1, ey - 1), (ex + 2, ey - 1)):  # sobrancelha brava
        if cv.px[y][x] is not None:
            cv.px[y][x] = G_CONT
    if nivel >= 2:  # palpebra inchada cobre a metade de cima
        cv.px[ey][ex] = cv.px[ey][ex + 1] = G_ROXO
        cv.px[ey - 1][ex + 1] = G_CONT


def olho_x(cv, ex, ey, nivel):
    """Olho em X (atordoado); com dano o roxo em volta continua."""
    if nivel >= 2:
        _olho_roxo(cv, ex, ey, True)
    for dx, dy in OLHO_X:
        if cv.inside(ex + dx, ey + dy):
            cv.px[ey + dy][ex + dx] = G_CONT


def apaga_cores(cv, nivel):
    """1-2 golpes: peito e bico ja perdem o brilho; 5+ golpes: todas as cores apagadas."""
    if nivel < 1:
        return
    mapa = G_APAGADO if nivel >= 3 else G_APAGADO_LEVE
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c in mapa:
            cv.px[y][x] = mapa[c]


def falha(cv, pts):
    """Falha de penas: pele rosada so onde ha corpo."""
    for x, y in pts:
        if cv.inside(x, y) and cv.px[y][x] in (G_CORPO, G_LUZ, G_ASA):
            cv.px[y][x] = G_PELE
