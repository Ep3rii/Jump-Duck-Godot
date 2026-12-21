"""Barril que rola (16 quadros de 16x16, visto de topo: a tampa redonda girando) e a parede fragil
que ele derruba (16 quadros de 16x16: 0 rachada inteira .. 15 quase so entulho)."""
import itertools
import math
import random

from revisao_47_palafitas_partes.tinta import bloco, folha, ponto, tira

T = 16
CONTORNO, ESCURO, MADEIRA, CLARO = "3e2731", "733e39", "b86f50", "e4a672"
FERRO, FERRO_CLARO = "5a6988", "8b9bb4"
PEDRA_FUNDO, PEDRA_SOMBRA, PEDRA, PEDRA_CLARA = "181425", "3a4466", "5a6988", "8b9bb4"
RAIO = 7.0
CENTRO = 7.5


def _cor_da_tampa(dx, dy, direcao):
    """Cor do pixel (dx, dy) a partir do centro, ou None fora da tampa."""
    dist = math.hypot(dx, dy)
    if dist > RAIO + 0.5:
        return None
    if dist > RAIO - 0.6:
        return CONTORNO
    if dist > RAIO - 2.0:
        return FERRO_CLARO if dy < -1 else FERRO
    # tabuas: faixas perpendiculares a 'direcao', com a junta escura
    faixa = (dx * direcao[0] + dy * direcao[1] + 8.0) % 3.0
    return ESCURO if faixa < 0.7 else MADEIRA


def _tampa(quadro):
    img = folha(T, T)
    angulo = quadro * math.tau / 16
    direcao = (math.cos(angulo), math.sin(angulo))
    for y, x in itertools.product(range(T), range(T)):
        tinta = _cor_da_tampa(x - CENTRO, y - CENTRO, direcao)
        if tinta:
            ponto(img, x, y, tinta)
    # o batoque (furo da rolha) gira junto e quebra a simetria das tabuas
    bx = round(CENTRO + 2.6 * math.cos(angulo + 1.2))
    by = round(CENTRO + 2.6 * math.sin(angulo + 1.2))
    bloco(img, bx, by, bx + 1, by + 1, CONTORNO)
    ponto(img, bx, by, CLARO)
    return img


def barril_rolando():
    return tira([_tampa(q) for q in range(16)])


def _pedra_rachada():
    img = folha(T, T)
    bloco(img, 0, 0, T - 1, T - 1, PEDRA)
    for y in (0, 8):
        bloco(img, 0, y, T - 1, y, PEDRA_CLARA)
        bloco(img, 0, y + 7, T - 1, y + 7, PEDRA_SOMBRA)
    for x, y0 in ((5, 1), (11, 9)):
        bloco(img, x, y0, x, y0 + 6, PEDRA_SOMBRA)
    for x, y in ((3, 3), (4, 4), (4, 5), (5, 6), (9, 10), (10, 11), (10, 12), (12, 13), (7, 9), (8, 10)):
        ponto(img, x, y, PEDRA_FUNDO)
    return img


def _ordem_de_queda():
    """Ordem fixa em que os pixels somem: os de cima antes, embaralhados (semente fixa, sem sorteio
    novo a cada geracao)."""
    sorteio = random.Random(50)
    pixels = [(x, y) for y in range(T) for x in range(T)]
    return sorted(pixels, key=lambda p: p[1] * 0.6 + sorteio.random() * 10.0)


def _quadro_quebrando(inteira, ordem, quadro):
    img = inteira.copy()
    some = len(ordem) * quadro // 16
    for x, y in ordem[:some]:
        img.putpixel((x, y), (0, 0, 0, 0))
    # entulho assentando no pe do bloco
    for i in range(min(quadro, 12)):
        ponto(img, (i * 5 + quadro) % T, T - 1 - (i % 2), PEDRA_SOMBRA if i % 3 else PEDRA_CLARA)
    return img


def parede_fragil():
    inteira = _pedra_rachada()
    ordem = _ordem_de_queda()
    return tira([_quadro_quebrando(inteira, ordem, q) for q in range(16)])
