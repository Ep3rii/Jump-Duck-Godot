"""Coracao do HUD perdendo a vida: racha, as metades caem e fica o vazio."""
from itertools import product

from revisao_03_itens_partes.cores import BRANCO, CONT, VERM_L, VERM_S
from revisao_03_itens_partes.coracao_hud import coracao_base
from revisao_03_itens_partes.quadros import copia
from torre_rei_partes.mascaras import borda_fora

# deslocamento (lado, queda) das metades em cada quadro da queda
QUEDA = ((1, 0), (1, 1), (1, 2), (2, 4), (2, 6), (2, 8), (2, 10), (2, 12))
MIGALHAS = (((3, 13), (12, 14), (6, 15)), ((4, 15), (11, 15)), ((9, 15),))


# rachadura em zigue-zague (x da coluna onde a metade direita comeca, por linha)
def _racha_x(y):
    return 8 if y % 4 in (0, 1) else 7


def coracao_perder(arte):
    cheio, oco, miolo = coracao_base(arte)
    ys = sorted({y for (_, y) in miolo})
    y0, y1 = ys[0], ys[-1]
    qs = []
    qd = copia(cheio)                          # pancada: miolo branco
    for (x, y) in miolo:
        qd[y][x] = BRANCO if (x, y + 1) in miolo else VERM_L
    qs.append(qd)
    for fim in (y0 + 3, y0 + 7, y1):          # a rachadura descendo
        qs.append(_rachando(cheio, y0, fim))
    # as duas metades (cada uma com contorno no corte) se afastam 1-2 px e caem pelo fundo
    metades = _metades(cheio)
    for k, (sx, sy) in enumerate(QUEDA):
        qd = copia(oco)
        for metade, s in zip(metades, (-1, 1)):
            _pinta_metade(qd, metade, s * sx, sy)
        qs.append(qd)
    for migalhas in MIGALHAS:
        qd = copia(oco)
        for (x, y) in migalhas:
            qd[y][x] = VERM_S
        qs.append(qd)
    qs.append(copia(oco))
    return qs


def _rachando(cheio, y0, fim):
    qd = copia(cheio)
    for y in range(y0 - 1, fim + 1):
        x = _racha_x(y)
        if qd[y][x] is not None:
            qd[y][x] = CONT
    return qd


def _metades(cheio):
    esq, dir_ = {}, {}
    for y, x in product(range(16), range(16)):
        p = cheio[y][x]
        if p is None:
            continue
        (esq if x < _racha_x(y) else dir_)[(x, y)] = p
    return esq, dir_


def _pinta_metade(qd, metade, dx_metade, sy):
    pts = {}
    for (x, y), p in metade.items():
        pts[(x + dx_metade, y + sy)] = p
    corte = borda_fora(set(pts))
    for (x, y) in corte:
        if 0 <= x < 16 and 0 <= y < 16 and (x, y) not in pts and \
                any((x + dx, y) in pts for dx in (-1, 1)):
            qd[y][x] = CONT
    for (x, y), p in pts.items():
        if 0 <= x < 16 and 0 <= y < 16:
            qd[y][x] = p
