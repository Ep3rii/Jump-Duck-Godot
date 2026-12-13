"""Sapo do brejo (16x16) que da dicas, como os bichos da fazenda: sentado de lado, olhando para a
DIREITA, pes na linha 14 (o contorno dos pes fica na 15). Pivo: (8, 15), meio da largura na
ultima linha, igual aos bichos de animal.gd.

Partes na grade: corpo e cabeca (g), coxa de tras (h), barriga (b), papo que infla (s), olho
saltado (y iris, p pupila, G palpebra, k risco), boca (k fechada, m aberta), pintas (d), dedos (f).
Tiras: parado 0-15 (respira, infla o papo duas vezes, pisca e olha para o lado) e fala 16-31
(boca abre e fecha, cabeca balanca, papo pulsa no ritmo da fala)."""
import math

from revisao_09_bichos_partes.grade import desenha
from revisao_40_ideias_partes.formas import elipse, fecha, nova, ponto, troca_onde

LADO = 16
PIVO = (8, 15)
SAPO_CORES = {
    "g": ("63c74d", "3e8948", "265c42"), "h": ("3e8948", "265c42", "265c42"),
    "b": ("ead4aa", "e4a672", "c28569"), "s": ("ead4aa", "ead4aa", "e4a672"),
    "y": "fee761", "p": "181425", "G": "3e8948", "k": "265c42", "m": "a22633",
    "d": "265c42", "f": "3e8948",
}


def _corpo(g, resp):
    elipse(g, 4.4, 12.0 - 0.3 * resp, 2.7, 2.1, "h")      # coxa de tras (atras do corpo)
    cy = 11.6 - 0.5 * resp
    elipse(g, 7.0, cy, 5.4, 2.9 + 0.4 * resp, "g")
    for x, y in ((1, 14), (2, 14), (3, 14), (4, 14)):     # pe de tras com os dedos para tras
        ponto(g, x, y, "f")
    for dx, dy in ((-2.0, -1.6), (0.6, -2.3), (-3.6, -0.4)):
        ponto(g, 7.0 + dx, cy + dy, "d", so_cheio=True)
    return cy


def _cabeca(g, hy):
    elipse(g, 11.2, 9.6 + hy, 3.4, 2.3, "g")
    elipse(g, 10.6, 7.6 + hy, 1.8, 1.6, "g")              # olho saltado em cima da cabeca


def _olho(g, hy, olho, olhar):
    y0 = int(7 + hy)
    if olho == "fechado":
        for x in (10, 11):
            ponto(g, x, y0, "G")
            ponto(g, x, y0 + 1, "k")
        return
    topo = "G" if olho == "meio" else "y"
    ponto(g, 10, y0, topo)
    ponto(g, 11, y0, topo)
    pupila = 11 if olhar >= 0 else 10
    for x in (10, 11):
        ponto(g, x, y0 + 1, "p" if x == pupila else "y")


def _boca(g, hy, boca):
    ym = int(10 + hy)
    if boca == 0:
        for x in range(11, 15):
            ponto(g, x, ym, "k", so_cheio=True)
        return
    for x in range(11, 15 - boca):
        ponto(g, x, ym, "k", so_cheio=True)
    for x in range(15 - boca, 15):
        ponto(g, x, ym, "m")
    for k in range(boca):                                 # o queixo desce quando a boca abre
        ponto(g, 14 - k, ym + 1 + k, "m" if k < boca - 1 else "b")
        ponto(g, 13 - k, ym + 2 + k, "b")


def _barriga_e_papo(g, hy, papo):
    ym = int(10 + hy)
    troca_onde(g, "g", "b", lambda x, y: y > ym and x >= 9 and y <= 13)
    if papo > 0:
        elipse(g, 11.6, 11.4 + 0.5 * hy, 1.2 + 0.9 * papo, 0.9 + 0.6 * papo, "s")
        troca_onde(g, "s", "g", lambda x, y: y <= ym)


def _braco(g):
    for y in (12, 13, 14):
        ponto(g, 12, y, "f")
    ponto(g, 13, 14, "f")


def sapo(resp=0.0, papo=0, olho="aberto", olhar=1, boca=0, hy=0):
    """resp -1..1 (respiracao), papo 0..2, olho aberto/meio/fechado, olhar 1 frente / -1 tras,
    boca 0..2, hy = cabeca sobe (-1) ou abaixa (1)."""
    g = nova(LADO, LADO)
    _corpo(g, resp)
    _cabeca(g, hy)
    _barriga_e_papo(g, hy, papo)
    _braco(g)
    _olho(g, hy, olho, olhar)
    _boca(g, hy, boca)
    g[15] = ["."] * LADO
    return desenha(fecha(g), SAPO_CORES)


# o papo enche rapido e esvazia devagar (valores quebrados: cada quadro um tamanho)
PARADO_PAPO = (0, 0, 0.6, 1.3, 2.0, 1.6, 0.9, 0.3, 0, 0, 0, 0.7, 1.5, 1.0, 0.4, 0)
PARADO_OLHO = {8: "meio", 9: "fechado", 10: "meio"}
PARADO_OLHAR = {13: -1, 14: -1}


def sapo_parado():
    return [sapo(resp=math.sin(2 * math.pi * i / 16.0), papo=PARADO_PAPO[i],
                 olho=PARADO_OLHO.get(i, "aberto"), olhar=PARADO_OLHAR.get(i, 1),
                 hy=1 if i in (6, 7) else 0) for i in range(16)]


FALA = [  # (boca, cabeca, papo)
    (0, 0, 1), (1, 0, 1), (2, -1, 0), (2, -1, 1), (1, 0, 2), (0, 0, 2), (1, 0, 1), (2, -1, 1),
    (1, -1, 0), (0, 0, 0), (2, 0, 1), (2, -1, 2), (1, -1, 2), (0, 0, 1), (1, 1, 0), (0, 1, 0)]


def sapo_fala():
    return [sapo(resp=0.6 * math.sin(2 * math.pi * i / 8.0), papo=papo, boca=boca, hy=hy,
                 olho="meio" if i == 12 else "aberto") for i, (boca, hy, papo) in enumerate(FALA)]
