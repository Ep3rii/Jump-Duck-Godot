"""Pecas do lado de fora: cesto do cabo, arcos da muralha e telhas."""
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO, CONTORNO_MADEIRA = "181425", "3e2731"
VIME, VIME_CLARO, VIME_ESCURO = "c28569", "e4a672", "733e39"
PALHA = "ead4aa"
PEDRA, PEDRA_CLARA, PEDRA_ESCURA = "3a4466", "5a6988", "262b44"
TELHA, TELHA_CLARA, TELHA_ESCURA = "a22633", "e43b44", "3e2731"
QUADROS = 16


def _trama(img, y):
    """Uma linha do vime, que estreita para baixo."""
    recuo = 2 + (y - 5) // 4
    for x in range(recuo, 40 - recuo):
        ponto(img, x, y, VIME if (x // 3 + y // 2) % 2 else VIME_ESCURO)


def _fita(img, x, fase):
    for d in range(5):
        ponto(img, x + round(math.sin(fase * math.tau) * d * 0.7), 14 + d, "feae34" if d % 2 else "f77622")


def cesto_vento():
    """40x20: a borda (linha 2) e onde o pato pisa; as fitas penduradas voam com o vento."""
    quadros = []
    for q in range(QUADROS):
        img = folha(40, 20)
        bloco(img, 1, 2, 38, 4, VIME_CLARO)
        bloco(img, 1, 4, 38, 4, VIME_ESCURO)
        for y in range(5, 15):
            _trama(img, y)
        for x in range(2, 38, 4):
            ponto(img, x, 2, PALHA)
        for x, atraso in ((8, 0), (20, 5), (31, 10)):
            _fita(img, x, (q + atraso) / QUADROS)
        quadros.append(contorna(img, CONTORNO_MADEIRA))
    return tira(quadros)


def arcada():
    """Tres pecas de 16x16: pilar, arco que nasce a direita do pilar e arco que nasce a esquerda."""
    pilar, arco = folha(16, 16), folha(16, 16)
    bloco(pilar, 0, 0, 15, 15, PEDRA)
    bloco(pilar, 0, 0, 0, 15, CONTORNO)
    bloco(pilar, 15, 0, 15, 15, CONTORNO)
    bloco(pilar, 1, 0, 2, 15, PEDRA_CLARA)
    bloco(pilar, 13, 0, 14, 15, PEDRA_ESCURA)
    for y, x in ((7, 8), (15, 5)):
        bloco(pilar, 1, y, 14, y, PEDRA_ESCURA)
        bloco(pilar, x, y - 7, x, y, PEDRA_ESCURA)
    for x in range(16):
        fundo = 15 - round(math.sqrt(max(0, 225 - (15 - x) ** 2)))
        if fundo > 0:
            bloco(arco, x, 0, x, fundo - 1, PEDRA)
        ponto(arco, x, fundo, CONTORNO)
        if fundo > 2:
            ponto(arco, x, fundo - 1, PEDRA_ESCURA)
    return tira([pilar, arco, arco.transpose(0)])


def _fileira_de_telhas(img, y, desvio):
    for x in range(16):
        fase = (x + desvio) % 8
        ponto(img, x, y - (1 if fase in (0, 7) else 0), TELHA_ESCURA)
        if fase == 0:
            bloco(img, x, y - 3, x, y - 1, TELHA_ESCURA)
        if fase == 3:
            ponto(img, x, y - 3, TELHA_CLARA)


def telhado():
    """Tres desenhos de 16x16: fileiras de telhas com a ponta redonda."""
    quadros = []
    for desenho in range(3):
        img = folha(16, 16)
        bloco(img, 0, 0, 15, 15, TELHA)
        bloco(img, 0, 0, 15, 0, CONTORNO)
        bloco(img, 0, 1, 15, 1, TELHA_CLARA)
        for fileira, y in enumerate((5, 10, 15)):
            _fileira_de_telhas(img, y, 4 * (fileira % 2))
        falha = (3, 9, 13)[desenho]
        bloco(img, falha, 6 + desenho, falha + 1, 7 + desenho, TELHA_ESCURA)
        quadros.append(img)
    return tira(quadros)
