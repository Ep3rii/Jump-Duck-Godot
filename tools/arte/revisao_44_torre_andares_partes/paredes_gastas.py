"""Paredes gastas: tijolo miudo da escadaria (fase 7) e blocos rachados do vento forte (fase 8)."""
import random

from revisao_44_torre_andares_partes.parede_base import (
    LADO, MATIZ_MUSGO, PEDRA_LUZ, REJUNTE, GradeQueEmenda)

LARGURAS_MIUDO = (9, 7, 8, 10, 6, 8, 9, 7)          # soma 64
ALTURAS_MIUDO = (6, 5, 5, 6, 5, 5) * 2              # soma 64
MUSGOS = ((10, 11, 5), (47, 36, 4))    # x, y, comprimento
# altura da fiada e a largura dos blocos dela (cada fiada soma 64)
FIADAS_VENTO = ((12, (17, 11, 21, 15)), (9, (13, 22, 12, 17)), (14, (20, 14, 19, 11)),
                (8, (12, 18, 15, 19)), (12, (23, 12, 16, 13)), (9, (14, 19, 11, 20)))
RACHADURAS = ((8, 2), (39, 13), (22, 25), (56, 36), (12, 44), (45, 52))


def _tijolo_miudo(g, x0, y0, w, h, sorteio):
    """Um tijolo: quase sempre com um fio de luz comido; as vezes lascado ou faltando."""
    g.rect(x0, y0, x0 + w - 1, y0, REJUNTE)
    g.rect(x0, y0, x0, y0 + h - 1, REJUNTE)
    sorte = sorteio.random()
    if sorte < 0.03:                                 # falta: buraco com luz so na beira de baixo
        g.rect(x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 2, REJUNTE)
        g.rect(x0 + 2, y0 + h - 1, x0 + w - 2, y0 + h - 1, PEDRA_LUZ)
        return
    if sorte < 0.10:                                 # tijolo mais claro
        g.rect(x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1, PEDRA_LUZ)
        g.put(x0 + w - 1, y0 + h - 1, REJUNTE)
        return
    inicio = sorteio.randrange(0, 3)
    g.rect(x0 + 1 + inicio, y0 + 1, x0 + w - 1 - sorteio.randrange(0, 3), y0 + 1, PEDRA_LUZ)
    if sorte > 0.90:                                 # canto lascado
        g.rect(x0 + w - 2, y0 + h - 2, x0 + w - 1, y0 + h - 1, REJUNTE)


def _musgo(g, x, y, comprimento):
    """Musgo que corre no rejunte e pinga um pouco no tijolo de baixo."""
    for i in range(comprimento):
        g.rect(x + i, y, x + i, y + 1 + (i * 5 + x) % 3, MATIZ_MUSGO)


def parede_escadaria():
    g = GradeQueEmenda()
    sorteio = random.Random(77)
    y0 = 0
    for fiada, altura in enumerate(ALTURAS_MIUDO):
        x0 = fiada * 13 % 8 + (4 if fiada % 2 else 0)
        for i in range(len(LARGURAS_MIUDO)):
            largura = LARGURAS_MIUDO[(i + fiada * 3) % len(LARGURAS_MIUDO)]
            _tijolo_miudo(g, x0, y0, largura, altura, sorteio)
            x0 += largura
        y0 += altura
    for x, y, comprimento in MUSGOS:
        _musgo(g, x, y, comprimento)
    return g


def _bloco_irregular(g, x0, y0, w, h, sorteio):
    """Junta torta (cada bloco assenta 1 px acima ou abaixo) e fio de luz quebrado."""
    topo = y0 + sorteio.choice((-1, 0, 0, 1))
    g.rect(x0, topo, x0 + w, topo, REJUNTE)
    g.rect(x0, topo, x0, y0 + h, REJUNTE)
    corte = sorteio.randrange(3, w - 3)
    for x in range(x0 + 2, x0 + w - 1):
        if abs(x - x0 - corte) > 1:
            g.put(x, topo + 1, PEDRA_LUZ)
    g.rect(x0 + 1, topo + 2, x0 + 1, topo + h - sorteio.randrange(3, 5), PEDRA_LUZ)
    if sorteio.random() < 0.3:                       # fresta: a junta abriu e o vento passa
        g.rect(x0 + 3, y0 + h - 2, x0 + w - 4, y0 + h - 1, REJUNTE)


def _rachadura(g, x, y, passos, sorteio):
    """Risco em degraus descendo, com luz na beira direita de alguns trechos."""
    for _ in range(passos):
        g.put(x, y, REJUNTE)
        g.put(x, y + 1, REJUNTE)
        if sorteio.random() < 0.6:
            g.put(x + 1, y + 1, PEDRA_LUZ)
        x += sorteio.choice((-1, 1, 1))
        y += sorteio.choice((1, 2))


def parede_vento():
    g = GradeQueEmenda()
    sorteio = random.Random(808)
    y0 = 0
    for fiada, (altura, larguras) in enumerate(FIADAS_VENTO):
        x0 = fiada * 9
        for largura in larguras:
            _bloco_irregular(g, x0, y0, largura, altura, sorteio)
            x0 += largura
        y0 += altura
    assert y0 == LADO, "fiadas do vento somam %d, esperado %d" % (y0, LADO)
    for x, y in RACHADURAS:
        _rachadura(g, x, y, 6, sorteio)
    return g
