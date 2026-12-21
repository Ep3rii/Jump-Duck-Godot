"""Casa abandonada da palafita (80x64, pe no meio da base): 0 inteira, 1 so as paredes (o telhado dela
e uma passarela de palha em que o pato pisa)."""
from revisao_47_palafitas_partes.tinta import (CLARO, CONTORNO, ESCURO, FERRO_ESCURO, MADEIRA, MUSGO, MUSGO_CLARO,
                                               PALHA, PALHA_CLARA, bloco, folha, ponto, tira)

LARGURA, ALTURA = 80, 64
PAREDE_X0, PAREDE_X1 = 6, 73


def _paredes(img, topo):
    bloco(img, PAREDE_X0, topo, PAREDE_X1, ALTURA - 1, CONTORNO)
    bloco(img, PAREDE_X0 + 1, topo, PAREDE_X1 - 1, ALTURA - 2, ESCURO)
    for x in range(PAREDE_X0 + 2, PAREDE_X1 - 1, 6):
        bloco(img, x, topo, x + 3, ALTURA - 2, MADEIRA)
        bloco(img, x, topo, x, ALTURA - 2, CLARO)
        ponto(img, x + 2, topo + 5 + (x * 7) % 19, ESCURO)
    bloco(img, PAREDE_X0 + 1, topo, PAREDE_X1 - 1, topo + 1, CONTORNO)
    _porta(img)
    _janela(img, 52, ALTURA - 25)


def _porta(img):
    bloco(img, 18, ALTURA - 24, 33, ALTURA - 2, CONTORNO)
    bloco(img, 20, ALTURA - 22, 31, ALTURA - 2, FERRO_ESCURO)
    # a folha da porta ficou pendurada, meio aberta
    bloco(img, 27, ALTURA - 21, 31, ALTURA - 2, ESCURO)
    bloco(img, 27, ALTURA - 21, 27, ALTURA - 2, CONTORNO)
    ponto(img, 29, ALTURA - 11, PALHA)


def _janela(img, x, y):
    bloco(img, x, y, x + 13, y + 12, CONTORNO)
    bloco(img, x + 1, y + 1, x + 12, y + 11, FERRO_ESCURO)
    for i in range(12):  # duas tabuas pregadas em cruz
        bloco(img, x + 1 + i, y + 1 + i * 10 // 11, x + 1 + i, y + 2 + i * 9 // 11, CLARO)
        bloco(img, x + 12 - i, y + 1 + i * 10 // 11, x + 12 - i, y + 2 + i * 9 // 11, MADEIRA)


def _telhado(img):
    """Duas aguas de palha com um buraco a direita."""
    for y in range(26):
        meia = 14 + y
        x0, x1 = 40 - meia, 39 + meia
        bloco(img, x0, y + 2, x1, y + 2, PALHA)
        for x in range(x0 + (-x0 * 4 - y) % 11, x1 + 1, 11):
            ponto(img, x, y + 2, PALHA_CLARA)
        for x in range(x0 + (-x0 - y * 2) % 7, x1 + 1, 7):
            ponto(img, x, y + 2, CLARO)
        ponto(img, x0, y + 2, CONTORNO)
        ponto(img, x1, y + 2, CONTORNO)
    bloco(img, 26, 1, 53, 1, CONTORNO)
    for x in range(1, 79):
        ponto(img, x, 28 + (x * 5) % 3, CONTORNO)
        for y in range(28, 28 + (x * 5) % 3):
            ponto(img, x, y, CLARO)
    bloco(img, 55, 12, 62, 17, CONTORNO)
    bloco(img, 56, 13, 61, 16, FERRO_ESCURO)
    bloco(img, 18, 14, 25, 15, MUSGO)
    bloco(img, 19, 13, 23, 13, MUSGO_CLARO)


def casa():
    inteira, paredes = folha(LARGURA, ALTURA), folha(LARGURA, ALTURA)
    _paredes(inteira, 28)
    _telhado(inteira)
    _paredes(paredes, 32)
    return tira([inteira, paredes])
