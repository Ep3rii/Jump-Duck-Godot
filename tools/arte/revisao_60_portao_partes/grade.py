"""A grade vista de lado: duas barras grossas juntas, cintas com rebites e pontas de lanca."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto
from revisao_60_portao_partes.medidas import (ALTURA, CONTORNO, FERRO, FERRO_CLARO, FERRO_ESCURO, GRADE_LARGURA, GRADE_X,
                                              LARGURA, OURO, TORRE)

TOPO = TORRE - 16  # fechada, a grade ja aparece no pe da janela da torre
PONTA = 9
CINTAS = (TOPO + 3, TORRE + 6, TORRE + 24, TORRE + 42)


def _barra(img, x):
    fim = ALTURA - 2 - PONTA
    bloco(img, x, TOPO, x + 5, fim, FERRO)
    bloco(img, x, TOPO, x + 1, fim, FERRO_CLARO)
    bloco(img, x + 5, TOPO, x + 5, fim, FERRO_ESCURO)
    for passo in range(PONTA):
        recuo = passo // 3
        bloco(img, x + recuo, fim + 1 + passo, x + 5 - recuo, fim + 1 + passo, FERRO)
        ponto(img, x + recuo, fim + 1 + passo, FERRO_CLARO)


def _cinta(img, y):
    fim = GRADE_X + GRADE_LARGURA - 1
    bloco(img, GRADE_X, y, fim, y + 6, CONTORNO)
    bloco(img, GRADE_X + 1, y + 1, fim - 1, y + 5, FERRO)
    bloco(img, GRADE_X + 1, y + 1, fim - 1, y + 1, FERRO_CLARO)
    bloco(img, GRADE_X + 1, y + 5, fim - 1, y + 5, FERRO_ESCURO)
    for x in (GRADE_X + 3, fim - 4):
        bloco(img, x, y + 3, x + 1, y + 4, OURO)


def grade():
    img = folha(LARGURA, ALTURA)
    for x in (GRADE_X + 1, GRADE_X + 9):
        _barra(img, x)
    contorna(img, CONTORNO)
    for y in CINTAS:
        _cinta(img, y)
    return img
