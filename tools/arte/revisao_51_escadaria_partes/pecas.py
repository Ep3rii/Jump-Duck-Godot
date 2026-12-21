"""Prato do contrapeso, estrado da roda, roldana e sino da Escadaria."""
import itertools
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO, ESCURO, MADEIRA, CLARO = "3e2731", "733e39", "b86f50", "e4a672"
FERRO, FERRO_CLARO = "5a6988", "8b9bb4"
OURO, OURO_CLARO, OURO_ESCURO = "feae34", "fee761", "f77622"
QUADROS = 16


def estrado(largura):
    """Tabua com cantoneiras de ferro: o topo do desenho e o chao do pato."""
    img = folha(largura, 8)
    bloco(img, 0, 0, largura - 1, 7, CONTORNO)
    bloco(img, 1, 1, largura - 2, 2, CLARO)
    bloco(img, 1, 3, largura - 2, 5, MADEIRA)
    bloco(img, 1, 6, largura - 2, 6, ESCURO)
    for x in (1, largura - 4):
        bloco(img, x, 1, x + 2, 6, FERRO)
        ponto(img, x + 1, 2, FERRO_CLARO)
    return img


def _roldana(quadro):
    img = folha(16, 16)
    giro = quadro * math.tau / QUADROS
    for x, y in itertools.product(range(16), range(16)):
        dist = math.hypot(x - 7.5, y - 7.5)
        if dist <= 6.3:
            ponto(img, x, y, FERRO_CLARO if 4.4 < dist else FERRO)
    contorna(img, CONTORNO)
    for passo in range(4):
        ponto(img, round(7.5 + passo * math.cos(giro)), round(7.5 + passo * math.sin(giro)), CONTORNO)
    return img


def roldana():
    return tira([_roldana(q) for q in range(QUADROS)])


def _meia_largura(y):
    """Perfil do sino (y a partir da coroa)."""
    if y < 4:
        return 3 + y
    if y < 18:
        return 7 + (y - 4) // 5
    return 10 + (y - 18)


def _sino(quadro):
    """Balanco do sino: cada linha desliza conforme a distancia da pendura."""
    img = folha(40, 32)
    angulo = 0.42 * math.sin(quadro * math.tau / QUADROS + 0.2)
    for y in range(22):
        centro = 20 + round(math.sin(angulo) * (y + 3))
        meia = _meia_largura(y)
        bloco(img, centro - meia, y + 3, centro + meia, y + 3, OURO)
        bloco(img, centro - meia + 1, y + 3, centro - meia + 2, y + 3, OURO_CLARO)
        bloco(img, centro + meia - 2, y + 3, centro + meia, y + 3, OURO_ESCURO)
    badalo = 20 + round(math.sin(angulo * 1.7) * 25)
    bloco(img, badalo - 1, 25, badalo + 1, 28, FERRO)
    contorna(img, CONTORNO)
    brilho = 20 + round(math.sin(angulo) * 12) - 3 + quadro % 5
    ponto(img, brilho, 9 + quadro // 5, OURO_CLARO)
    return img


def sino():
    return tira([_sino(q) for q in range(QUADROS)])
