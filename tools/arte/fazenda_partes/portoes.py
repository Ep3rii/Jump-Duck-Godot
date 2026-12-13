"""Portao de cerca (16x48) e porteira alta (16x96) que afundam no chao: 0 = fechado, 15 = aberto."""
from fazenda_partes.camada import N, vazio
from fazenda_partes.cores import CONT, MAD, MAD_L, MAD_S

PORTAO_W, PORTAO_H = 16, 48
# Altura visivel do portao (topo das ripas) em cada quadro: 0 = fechado, segura 1 quadro,
# afunda acelerando e some (15 = aberto, passagem livre).
PORTAO_ALTURAS = [46, 46, 45, 44, 42, 39, 35, 30, 25, 19, 13, 8, 4, 2, 1, 0]

# Porteira de 16x96 (6 blocos) que substitui a porta alta: 3 tabuas inteiras de cima a baixo com
# ponta (inteiras, sem emenda), 5 travessas pregadas e 2 maos-francesas em vaos alternados (o 2o
# e o 4o), para ler como UMA porteira e nao como cercas empilhadas. Mesmo sentido da cerca_portao: 0 = fechada,
# segura 1 quadro, afunda acelerando (easing quadratico) e o quadro 15 fica vazio.
ALTA_H = 96
ALTA_CHEIO = 94
ALTA_ALTURAS = [ALTA_CHEIO, ALTA_CHEIO] + [
    round(ALTA_CHEIO * (1 - ((q - 1) / 14) ** 2)) for q in range(2, 15)] + [0]
ALTA_TRAVESSAS = (8, 26, 44, 62, 80)


def _ripa(qd, x0, topo, altura):
    """Ripa de 4 px (contorno, luz, meio, contorno) com ponta de 2 px no alto."""
    for y in range(topo, altura):
        qd[y][x0] = CONT
        qd[y][x0 + 1] = MAD_L
        qd[y][x0 + 2] = MAD
        qd[y][x0 + 3] = CONT
    qd[topo][x0 + 1] = CONT
    qd[topo][x0 + 2] = CONT
    qd[topo][x0] = None
    qd[topo][x0 + 3] = None


def _travessa(qd, y0, altura):
    """Travessa pregada: contorno, luz, meio, sombra, contorno (como as tabuas da cerca)."""
    for x in range(PORTAO_W):
        qd[y0][x] = CONT
        qd[y0 + 1][x] = MAD_L
        qd[y0 + 2][x] = MAD
        qd[y0 + 3][x] = MAD_S
        qd[y0 + 4][x] = CONT
        if y0 + 5 < altura and qd[y0 + 5][x] in (MAD_L, MAD):
            qd[y0 + 5][x] = MAD_S            # sombra da travessa na ripa
    for x in (2, 8, 14):                      # pregos
        qd[y0 + 2][x] = CONT


def _coluna_diagonal(qd, x, y):
    """Uma coluna da mao-francesa: contorno, meio, sombra, contorno."""
    for yy, cor in ((y - 1, CONT), (y, MAD), (y + 1, MAD_S), (y + 2, CONT)):
        if 0 <= yy < len(qd):
            qd[yy][x] = cor


def _portao_cheio():
    """Portao de cerca 16x46: 3 ripas de 4 px com ponta (a do meio mais alta), 3 travessas
    pregadas por cima e uma mao-francesa na diagonal entre as duas de baixo. Cores da cerca."""
    H = 46
    qd = vazio(PORTAO_W, H)
    for x0, topo in ((0, 2), (6, 0), (12, 2)):
        _ripa(qd, x0, topo, H)
        for y in range(topo + 1, H, 9):          # veio da madeira
            qd[min(H - 1, y + 4)][x0 + 2] = MAD_S
    # mao-francesa (diagonal de baixo-esq. para cima-dir.) entre a travessa do meio e a de baixo
    for i in range(12):
        _coluna_diagonal(qd, 1 + i, 33 - (i * 2) // 3 - 1)
    for y0 in (7, 21, 35):
        _travessa(qd, y0, H)
    return qd


def _mao_francesa(qd, y_baixo, y_cima):
    """Diagonal de baixo-esq. (x=1) para cima-dir. (x=14) dentro de um vao, coluna a coluna
    (como a da cerca_portao): contorno, meio, sombra, contorno."""
    for i in range(12):
        _coluna_diagonal(qd, 1 + i, y_baixo - round(i * (y_baixo - y_cima) / 11))


def _porteira_cheia():
    H = ALTA_CHEIO
    qd = vazio(PORTAO_W, H)
    for x0, topo in ((0, 2), (6, 0), (12, 2)):
        _ripa(qd, x0, topo, H)
        for y in range(topo + 5, H, 11):          # veio da madeira
            qd[y][x0 + 2] = MAD_S
    t = ALTA_TRAVESSAS
    _mao_francesa(qd, t[4] - 3, t[3] + 5)        # vao de baixo (travessas 4-5)
    _mao_francesa(qd, t[2] - 3, t[1] + 5)        # vao do meio de cima (travessas 2-3)
    for y0 in t:
        _travessa(qd, y0, H)
    return qd


def _quadro_afundado(cheio, h, altura):
    """O topo fica h px acima do chao; o que passa do chao (a base) esta enterrado."""
    qd = vazio(PORTAO_W, altura)
    for sy in range(len(cheio)):
        y = altura - h + sy
        if 0 <= y < altura:
            qd[y] = list(cheio[sy])
    return qd


def cerca_portao():
    """Quadro q: o topo das ripas fica PORTAO_ALTURAS[q] px acima do chao; o que passa do chao
    (a base do portao) nao aparece, esta enterrado."""
    cheio = _portao_cheio()
    return [_quadro_afundado(cheio, PORTAO_ALTURAS[q], PORTAO_H) for q in range(N)]


def cerca_portao_alta():
    cheio = _porteira_cheia()
    return [_quadro_afundado(cheio, ALTA_ALTURAS[q], ALTA_H) for q in range(N)]
