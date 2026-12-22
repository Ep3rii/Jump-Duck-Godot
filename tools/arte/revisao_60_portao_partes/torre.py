"""A torre que guarda a grade: cantoneiras, a aguia de ouro do Rei e tres janelas, a do meio com a grade
subindo pela corrente e as dos lados com os contrapesos descendo."""
from itertools import product

from revisao_47_palafitas_partes.tinta import bloco, folha, ponto
from revisao_60_portao_partes.medidas import (BEIRA, BRONZE, CONTORNO, CURSO, FERRO, FERRO_CLARO, FERRO_ESCURO,
                                              GRADE_LARGURA, GRADE_X, LARGURA, OURO, OURO_CLARO, PEDRA, PEDRA_CLARA,
                                              PEDRA_ESCURA, TORRE, subida)

FIADA = 8
JANELA_Y = (38, 81)
JANELAS_DO_PESO = (9, 41)  # x; 6 px de vao
PESO_LARGURA, PESO_ALTURA, PESO_CURSO = 6, 15, 20
BRASAO = ["o...............o", "oo.............oo", "ooo....yy.....ooo", "oooo..yyoo...oooo", ".ooooooyyoooooooo",
          "..ooooooyooooooo.", "...oooooyoooooo..", ".....ooooooooo...", "......oooooo.....", ".......oooo......",
          "......b.oo.b.....", ".....b..oo..b...."]
CORES_DO_BRASAO = {"o": OURO, "y": OURO_CLARO, "b": BRONZE}


def _moldura(img, x0, y0, x1, y1, cheio):
    """Caixa de contorno com luz em cima e sombra embaixo."""
    bloco(img, x0, y0, x1, y1, CONTORNO)
    bloco(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, cheio)
    bloco(img, x0 + 1, y0 + 1, x1 - 1, y0 + 1, PEDRA_CLARA)
    bloco(img, x0 + 1, y1 - 1, x1 - 1, y1 - 1, PEDRA_ESCURA)


def _pedras(img):
    direita = LARGURA - BEIRA - 1
    _moldura(img, BEIRA, 0, direita, TORRE - 1, PEDRA)
    for fiada in range(TORRE // FIADA):
        y = fiada * FIADA
        bloco(img, BEIRA + 1, y, direita - 1, y, PEDRA_ESCURA)
        for x in range(BEIRA + (7 if fiada % 2 else 14), direita, 14):
            bloco(img, x, y, x, y + FIADA - 1, PEDRA_ESCURA)


def _cornijas(img):
    _moldura(img, 0, 0, LARGURA - 1, 6, PEDRA)
    _moldura(img, 0, TORRE - 12, LARGURA - 1, TORRE - 1, PEDRA)
    for x in range(5, LARGURA - 4, 9):
        bloco(img, x, TORRE - 7, x + 1, TORRE - 6, OURO)


def _brasao(img):
    _moldura(img, 15, 10, 40, 32, PEDRA_ESCURA)
    for linha, coluna in product(range(len(BRASAO)), range(len(BRASAO[0]))):
        letra = BRASAO[linha][coluna]
        if letra in CORES_DO_BRASAO:
            ponto(img, 19 + coluna, 15 + linha, CORES_DO_BRASAO[letra])


def _corrente(img, x, y0, y1, anda):
    """Elos de 4 px que escorregam com a grade."""
    for y in range(y0, y1 + 1):
        elo = (y + anda) % 6
        bloco(img, x, y, x + 1, y, FERRO_CLARO if elo < 4 else FERRO_ESCURO)


def _janela_da_grade(img, grade, quadro):
    y0, y1 = JANELA_Y
    x0, x1 = GRADE_X - 1, GRADE_X + GRADE_LARGURA
    bloco(img, x0, y0, x1, y1, CONTORNO)
    sobe = subida(quadro)
    _corrente(img, LARGURA // 2 - 1, y0, y1, sobe)
    img.alpha_composite(grade.crop((x0, y0 + sobe, x1 + 1, y1 + 1 + sobe)), (x0, y0))


def _janela_do_peso(img, x, quadro):
    y0, y1 = JANELA_Y
    bloco(img, x - 1, y0, x + PESO_LARGURA, y1, CONTORNO)
    desce = round(PESO_CURSO * subida(quadro) / CURSO)
    topo = y0 + 5 + desce
    _corrente(img, x + 2, y0, topo, -desce)
    bloco(img, x, topo, x + PESO_LARGURA - 1, topo + PESO_ALTURA, FERRO)
    bloco(img, x, topo, x, topo + PESO_ALTURA, FERRO_CLARO)
    bloco(img, x + PESO_LARGURA - 1, topo, x + PESO_LARGURA - 1, topo + PESO_ALTURA, FERRO_ESCURO)
    bloco(img, x, topo + 6, x + PESO_LARGURA - 1, topo + 7, OURO)


def torre(grade, quadro):
    img = folha(LARGURA, TORRE)
    _pedras(img)
    _brasao(img)
    _janela_da_grade(img, grade, quadro)
    for x in JANELAS_DO_PESO:
        _janela_do_peso(img, x, quadro)
    _cornijas(img)
    return img
