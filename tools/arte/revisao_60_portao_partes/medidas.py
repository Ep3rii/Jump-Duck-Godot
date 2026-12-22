"""Medidas do portao de ferro visto de perfil (px do jogo). A folha junta a torre (em cima) e a passagem
(embaixo); a grade corre pelo meio das duas, e por isso todas usam as mesmas medidas."""
LARGURA = 56  # a torre tem 48 (3 blocos) e a cornija passa 4 de cada lado
TORRE, PASSAGEM = 96, 64
ALTURA = TORRE + PASSAGEM
BEIRA = 4
GRADE_X, GRADE_LARGURA = 20, 16
QUADROS = 16
CURSO = 57  # px que a grade sobe: as pontas ainda aparecem embaixo da torre
CONTORNO = "181425"
PEDRA_FUNDA, PEDRA_ESCURA, PEDRA, PEDRA_CLARA = "262b44", "3a4466", "5a6988", "8b9bb4"
FERRO_ESCURO, FERRO, FERRO_CLARO = "262b44", "5a6988", "8b9bb4"
BRONZE, OURO, OURO_CLARO = "be4a2f", "feae34", "fee761"


def subida(quadro):
    """Quanto a grade ja subiu (px): 0 fechada, CURSO erguida."""
    return round(CURSO * quadro / (QUADROS - 1))
