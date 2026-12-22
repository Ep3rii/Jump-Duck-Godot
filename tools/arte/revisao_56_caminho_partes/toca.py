"""Pecas da toca das raposas (raizes, facho de sol, arvore oca) e a lama funda da beira do brejo."""
import math

from revisao_47_palafitas_partes.tinta import bloco, folha, ponto, tira

CONTORNO, ESCURO, MADEIRA, CLARO, BRILHO = "3e2731", "733e39", "b86f50", "c28569", "e4a672"
SOL, SOL_CLARO, BRANCO = "fee761", "ead4aa", "ffffff"
QUADROS = 16
# (x inicial, comprimento, desvio total em px) de cada fio, por desenho
RAIZES = (((3, 20, 3), (8, 13, -2), (12, 8, 2)), ((5, 14, -3), (10, 22, 2)), ((2, 9, 2), (7, 17, 3), (13, 12, -3)))
# (x, y inicial, passo por quadro): poeira descendo no facho; 16 quadros fecham a volta
POEIRA = ((3, 2, 1), (11, 9, 1), (7, 5, 2))
GRADE_DO_FACHO = [(x, y) for y in range(16) for x in range(0, 16, 2) if (y + x) % 4 == 0]
BOLHAS_DE_LAMA = ((4, 0), (12, 7))  # (x, quadro em que nasce)


def _fio_de_raiz(img, x, comprimento, desvio):
    for y in range(comprimento):
        centro = x + round(desvio * math.sin(y / comprimento * 2.2))
        largura = 1 if y < comprimento * 0.6 else 0
        bloco(img, centro - 1, y, centro + largura + 1, y, CONTORNO)
        bloco(img, centro, y, centro + largura, y, MADEIRA if y % 5 else CLARO)
    ponto(img, x + round(desvio * math.sin(2.2)), comprimento, CONTORNO)


def raizes_toca():
    desenhos = []
    for fios in RAIZES:
        img = folha(16, 24)
        for x, comprimento, desvio in fios:
            _fio_de_raiz(img, x, comprimento, desvio)
        desenhos.append(img)
    return tira(desenhos)


def facho_sol():
    """Luz em quadriculado (1 pixel em cada 4), com graos de poeira descendo."""
    quadros = []
    for q in range(QUADROS):
        img = folha(16, 16)
        for x, y in GRADE_DO_FACHO:
            ponto(img, x, y, SOL if 3 < x < 12 else SOL_CLARO)
        for x, y, passo in POEIRA:
            ponto(img, x, (y + q * passo) % 16, BRANCO)
        quadros.append(img)
    return tira(quadros)


def arvore_oca():
    """Cinco blocos: oco (dois desenhos), casca da esquerda, casca da direita e a borda rasgada do oco."""
    oco_liso, oco_com_no, esquerda, direita, borda = (folha(16, 16) for _ in range(5))
    for img in (oco_liso, oco_com_no, borda):
        bloco(img, 0, 0, 15, 15, ESCURO)
        for x, y0, y1 in ((2, 0, 9), (6, 5, 15), (11, 0, 4), (11, 9, 15), (14, 3, 12)):
            bloco(img, x, y0, x, y1, CONTORNO)
    bloco(oco_com_no, 4, 6, 8, 10, CONTORNO)
    bloco(oco_com_no, 5, 7, 7, 9, MADEIRA)
    for x in range(16):
        for y in range((3, 5, 2, 1, 4, 7, 6, 3, 1, 2, 5, 8, 6, 4, 2, 3)[x]):
            borda.putpixel((x, y), (0, 0, 0, 0))
        ponto(borda, x, (3, 5, 2, 1, 4, 7, 6, 3, 1, 2, 5, 8, 6, 4, 2, 3)[x], CONTORNO)
    bloco(esquerda, 0, 0, 15, 15, MADEIRA)
    bloco(esquerda, 0, 0, 0, 15, CONTORNO)
    bloco(esquerda, 1, 0, 2, 15, BRILHO)
    bloco(esquerda, 13, 0, 14, 15, ESCURO)
    bloco(esquerda, 15, 0, 15, 15, CONTORNO)
    for x, y0, y1 in ((5, 1, 7), (8, 6, 14), (11, 0, 5), (5, 11, 15)):
        bloco(esquerda, x, y0, x, y1, ESCURO)
        ponto(esquerda, x + 1, y0 + 1, CLARO)
    direita = esquerda.transpose(0)
    return tira([oco_liso, oco_com_no, esquerda, direita, borda])


def _superficie_da_lama(img, quadro):
    for x in range(16):
        alto = 1 if math.sin((x / 16 + quadro / QUADROS) * math.tau) > 0.3 else 0
        bloco(img, x, 1 - alto, x, 13, ESCURO)
        ponto(img, x, 1 - alto, MADEIRA)
        if (x + quadro) % 16 in (3, 4, 5):
            ponto(img, x, 2 - alto, CLARO)


def _bolhas_da_lama(img, quadro):
    for x, nasce in BOLHAS_DE_LAMA:
        idade = (quadro - nasce) % QUADROS
        if idade < 6:
            bloco(img, x, 3 - idade // 3, x + 1, 4 - idade // 3, CLARO)
            ponto(img, x, 3 - idade // 3, BRILHO)


def lama_funda():
    """16x14: a lama tapa o pato ate a cintura e a metade de baixo tapa o capim do fundo; a superficie ondula devagar e solta bolhas."""
    quadros = []
    for q in range(QUADROS):
        img = folha(16, 14)
        _superficie_da_lama(img, q)
        for x, y in ((2, 5), (9, 7), (13, 4), (6, 8), (12, 10), (3, 12)):
            bloco(img, x, y, x + 2, y, CONTORNO)
        _bolhas_da_lama(img, q)
        quadros.append(img)
    return tira(quadros)
