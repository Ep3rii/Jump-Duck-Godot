"""Onda da rabada: 16 quadros de 32x16 com a base na linha d'agua (pivo (16, 16)), correndo
para a direita. Crista com espuma enrolando para a frente, faixas claras correndo para tras
(parece que a agua passa por dentro da onda) e borrifo saindo da crista; fecha o laco no 16.
Contorno 124e89 (o azul-escuro das gotas do jacare) em cima e nos lados; a base nao tem
contorno porque emenda na agua da fase."""
import math

from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc

ONDA_W, ONDA_H = 32, 16
QUADROS_ONDA = 16
ESPUMA, ESPUMA_SOMBRA = hexc("ffffff"), hexc("c0cbdc")
AGUA_CLARA, AGUA, AGUA_CONTORNO = hexc("2ce8f5"), hexc("0099db"), hexc("124e89")
INICIO, FIM = 1, 30          # colunas da base da onda
ALTURA_CRISTA = 11           # linhas acima da base no meio do laco
CRISTA_X = 20                # a crista fica para a frente: costas compridas, frente em pe
PERIODO_FAIXAS = 8           # as faixas claras andam 1 px por quadro (laco de 8 dentro dos 16)
# labio enrolando (dx, dy a partir do alto da crista): 2 a 3 linhas, caindo na ponta
LABIO = ((1, 0), (2, 0), (3, 0), (4, 1), (5, 2), (1, 1), (2, 1), (3, 1), (4, 2), (5, 3),
         (1, 2), (2, 2), (3, 2))
_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def onda_quadro(f):
    """Quadro f (0..15) da onda."""
    fase = 2 * math.pi * f / QUADROS_ONDA
    altura = ALTURA_CRISTA + int(round(1.2 * math.sin(fase)))
    crista = CRISTA_X + int(round(math.sin(fase + 1.0)))
    massa, labio = _forma(altura, crista)
    cheio = massa | labio
    cv = Canvas(ONDA_W, ONDA_H)
    for x, y in massa:
        cv.px[y][x] = _cor(cheio, x, y, f)
    for x, y in labio:
        cv.px[y][x] = _cor_do_labio(cheio, x, y)
    _borrifo(cv, crista, altura, f)
    return cv


def _altura_coluna(x, altura, crista):
    if x <= crista:  # costas: subida longa e suave
        return altura * ((x - INICIO + 1) / (crista - INICIO + 1)) ** 1.6
    # frente concava: despenca logo depois da crista e deixa o oco debaixo do labio
    return altura * (1 - (x - crista) / (FIM + 1 - crista)) ** 2


def _forma(altura, crista):
    """Massa da onda (coluna a coluna) e o labio de espuma que enrola para a frente."""
    massa = set()
    for x in range(INICIO, FIM + 1):
        h = max(1, int(round(_altura_coluna(x, altura, crista))))
        massa |= {(x, y) for y in range(ONDA_H - h, ONDA_H)}
    topo = ONDA_H - altura
    labio = {(crista + dx, topo + dy) for dx, dy in LABIO} - massa
    return massa, labio


def _cor(cheio, x, y, f):
    """Contorno na beirada (menos na base), espuma no alto, faixas claras correndo no corpo."""
    if _na_beira(cheio, x, y):
        return AGUA_CONTORNO
    prof = y - min(yy for xx, yy in cheio if xx == x)
    if prof <= 1:
        return ESPUMA if (x + f) % 3 else ESPUMA_SOMBRA
    if prof == 2:
        return ESPUMA_SOMBRA if (x + f) % 2 else AGUA_CLARA
    faixa = (x + f + y) % PERIODO_FAIXAS
    return AGUA_CLARA if faixa < 2 and prof <= 6 else AGUA


def _cor_do_labio(cheio, x, y):
    """Labio: contorno por cima e na ponta, espuma no miolo e sombra de espuma por baixo."""
    if (x, y - 1) not in cheio or (x + 1, y) not in cheio and (x, y + 1) not in cheio:
        return AGUA_CONTORNO
    return ESPUMA if (x, y + 1) in cheio else ESPUMA_SOMBRA


def _na_beira(cheio, x, y):
    return any((x + dx, y + dy) not in cheio and y + dy < ONDA_H for dx, dy in _V4)


def _borrifo(cv, crista, altura, f):
    """Borrifo de 1x2 saltando da crista para a frente e caindo (4 tempos, 2 gotas)."""
    for n in range(2):
        t = (f + n * 8) % QUADROS_ONDA // 4    # 0..3
        x = crista + 3 + t + n
        y = ONDA_H - altura - 3 + (t * t) // 2 - (1 - n)
        if 0 <= x < ONDA_W and 0 <= y and y + 1 < ONDA_H and cv.px[y][x] is None \
                and cv.px[y + 1][x] is None:
            cv.px[y][x] = ESPUMA
            cv.px[y + 1][x] = AGUA_CLARA
