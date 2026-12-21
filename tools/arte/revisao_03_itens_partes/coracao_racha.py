"""Coracao do HUD perdendo a vida: racha, as metades caem e fica o vazio."""
from itertools import product

from revisao_03_itens_partes.cores import BRANCO, CONT, VERM_L, VERM_S
from revisao_03_itens_partes.coracao_hud import CELULA_H, CELULA_W, FOLGA_X, coracao_base, encaixa
from revisao_03_itens_partes.quadros import copia
from torre_rei_partes.mascaras import borda_fora

# deslocamento (lado, queda) das metades em cada quadro: param antes do fundo da celula, para
# nunca serem cortadas, e se desfazem ali
QUEDA = ((1, 0), (1, 1), (1, 2), (2, 3), (2, 5), (2, 7), (2, 9))
MIGALHAS = (((5, 19), (14, 20), (8, 21)), ((6, 21), (13, 22)), ((11, 23),))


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
    # as duas metades (cada uma com contorno no corte) se afastam 1-2 px e caem
    metades = _metades(cheio)
    qs = [encaixa(qd) for qd in qs]
    for sx, sy in QUEDA:
        qd = encaixa(oco)
        for metade, s in zip(metades, (-1, 1)):
            _pinta_metade(qd, metade, FOLGA_X + s * sx, sy)
        qs.append(qd)
    qs.append(_desfazendo(oco, qs[-1]))
    for migalhas in MIGALHAS:
        qd = encaixa(oco)
        for (x, y) in migalhas:
            qd[y][x] = VERM_S
        qs.append(qd)
    qs.append(encaixa(oco))
    return qs


def _desfazendo(oco, metades_caidas):
    """As metades no ponto mais baixo viram um quadriculado de cacos."""
    qd = encaixa(oco)
    for y, x in product(range(CELULA_H), range(CELULA_W)):
        if y > 14 and (x + y) % 2 and metades_caidas[y][x] not in (None, CONT):
            qd[y][x] = VERM_S
    return qd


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
        if 0 <= x < CELULA_W and 0 <= y < CELULA_H and (x, y) not in pts and \
                any((x + dx, y) in pts for dx in (-1, 1)):
            qd[y][x] = CONT
    for (x, y), p in pts.items():
        if 0 <= x < CELULA_W and 0 <= y < CELULA_H:
            qd[y][x] = p
