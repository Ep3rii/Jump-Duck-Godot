"""A passagem por baixo da torre: a parede funda do vao, o trilho e a grade fechando o caminho."""
from revisao_47_palafitas_partes.tinta import bloco, folha
from revisao_60_portao_partes.medidas import (ALTURA, BEIRA, CONTORNO, GRADE_LARGURA, GRADE_X, LARGURA, PASSAGEM,
                                              PEDRA_ESCURA, PEDRA_FUNDA, TORRE, subida)

FIADA = 8


def _parede_funda():
    """Blocos escuros, para a grade e o pato se destacarem na frente."""
    img = folha(LARGURA, ALTURA)
    direita = LARGURA - BEIRA - 1
    bloco(img, BEIRA, TORRE, direita, ALTURA - 1, PEDRA_FUNDA)
    for fiada in range(PASSAGEM // FIADA):
        y = TORRE + fiada * FIADA
        bloco(img, BEIRA, y, direita, y, CONTORNO)
        bloco(img, BEIRA, y + 1, direita, y + 1, PEDRA_ESCURA)
        for x in range(BEIRA + (6 if fiada % 2 else 13), direita, 14):
            bloco(img, x, y, x, y + FIADA - 1, CONTORNO)
    for x in (GRADE_X - 1, GRADE_X + GRADE_LARGURA - 1):  # os dois trilhos
        bloco(img, x, TORRE, x + 1, ALTURA - 1, CONTORNO)
    for x in (BEIRA, direita):
        bloco(img, x, TORRE, x, ALTURA - 1, CONTORNO)
    bloco(img, BEIRA, TORRE, direita, TORRE + 2, CONTORNO)  # sombra da torre
    return img


def passagem(grade, quadro):
    img = _parede_funda()
    img.alpha_composite(grade.crop((0, subida(quadro), LARGURA, ALTURA)), (0, 0))
    return img.crop((BEIRA, TORRE, LARGURA - BEIRA, ALTURA))
