"""Bica, jorro, balde que enche e o ar preso no teto do poco."""
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO, CONTORNO_MADEIRA = "181425", "3e2731"
PEDRA, PEDRA_CLARA, PEDRA_ESCURA = "5a6988", "8b9bb4", "3a4466"
MADEIRA, CLARO, ESCURO = "b86f50", "c28569", "733e39"
AGUA, AGUA_CLARA, AGUA_FUNDA, ESPUMA = "0099db", "2ce8f5", "124e89", "ffffff"
AR, AR_CLARO = "262b44", "3a4466"
QUADROS = 16


def bica():
    """16x16: a carranca de pedra de onde a agua cai (sai pela linha de baixo)."""
    img = folha(16, 16)
    bloco(img, 2, 1, 13, 10, PEDRA)
    bloco(img, 2, 1, 13, 2, PEDRA_CLARA)
    bloco(img, 2, 9, 13, 10, PEDRA_ESCURA)
    bloco(img, 4, 11, 11, 13, PEDRA_ESCURA)
    bloco(img, 6, 11, 9, 14, CONTORNO)
    for x in (4, 10):
        bloco(img, x, 5, x + 1, 6, CONTORNO)
        ponto(img, x, 4, PEDRA_CLARA)
    return contorna(img, CONTORNO)


def _fio(img, x, linhas, tinta):
    for y in linhas:
        ponto(img, x, y, tinta)


def jorro():
    """8x16: a queda d'agua; os fios descem 1 px por quadro e a peca se empilha."""
    quadros = []
    for q in range(QUADROS):
        img = folha(8, 16)
        bloco(img, 1, 0, 6, 15, AGUA)
        bloco(img, 0, 0, 0, 15, AGUA_FUNDA)
        bloco(img, 7, 0, 7, 15, AGUA_FUNDA)
        for x, inicio, comprimento, tinta in ((2, 0, 6, AGUA_CLARA), (4, 7, 5, ESPUMA), (5, 3, 4, AGUA_CLARA),
                                              (3, 11, 3, AGUA_FUNDA)):
            _fio(img, x, [(inicio + d + q) % 16 for d in range(comprimento)], tinta)
        quadros.append(img)
    return tira(quadros)


def _aduelas(img):
    for x in range(7, 27, 6):
        bloco(img, x, 5, x, 21, ESCURO)
    for y in (8, 18):
        bloco(img, 2, y, 29, y, PEDRA)
        bloco(img, 2, y, 6, y, PEDRA_CLARA)


def balde():
    """32x24: a borda (linha 0) e onde o pato pisa; a janela da frente mostra a agua subindo."""
    quadros = []
    for q in range(QUADROS):
        img = folha(32, 24)
        bloco(img, 1, 1, 30, 3, CLARO)
        bloco(img, 1, 4, 30, 4, ESCURO)
        bloco(img, 2, 5, 29, 22, MADEIRA)
        bloco(img, 2, 5, 3, 22, CLARO)
        bloco(img, 28, 5, 29, 22, ESCURO)
        _aduelas(img)
        bloco(img, 13, 6, 18, 21, CONTORNO)
        if q:
            bloco(img, 14, 22 - q, 17, 21, AGUA)
            bloco(img, 14, 22 - q, 17, 22 - q, AGUA_CLARA)
        bloco(img, 0, 0, 31, 0, CONTORNO_MADEIRA)
        quadros.append(contorna(img, CONTORNO_MADEIRA))
    return tira(quadros)


def bolsao_ar():
    """16x16: a parede molhada, a linha d'agua na linha 10 e umas bolhas que sobem ate ela."""
    quadros = []
    for q in range(QUADROS):
        img = folha(16, 16)
        bloco(img, 0, 0, 15, 9, AR)
        for x, y in ((3, 2), (9, 5), (13, 1), (6, 7)):
            bloco(img, x, y, x + 1, y, AR_CLARO)
        for x in range(16):
            onda = 10 + round(0.5 + 0.5 * math.sin((x + q) * math.tau / 16))
            bloco(img, x, 10, x, onda, AR)
            ponto(img, x, onda, ESPUMA if (x + 2 * q) % 16 < 4 else AGUA_CLARA)
            bloco(img, x, onda + 1, x, 12, AGUA)
        ponto(img, 4, 15 - q % 4, AGUA_CLARA)
        ponto(img, 11, 15 - (q + 2) % 4, AGUA_CLARA)
        quadros.append(img)
    return tira(quadros)


def tocha_apagada():
    """8x16: o ferro e o cabo da tocha de parede, sem a chama (mesma fixacao, pixel (4, 13))."""
    img = folha(8, 16)
    bloco(img, 3, 7, 4, 13, ESCURO)
    bloco(img, 2, 6, 5, 7, CONTORNO_MADEIRA)
    bloco(img, 3, 12, 5, 14, PEDRA)
    ponto(img, 3, 12, PEDRA_CLARA)
    return contorna(img, CONTORNO)
