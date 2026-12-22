"""Gaiola do cadeado (fechada com as aves pulando e abrindo) e a gaiola larga, que balanca na corrente."""
import math

from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira
from revisao_59_topo_partes.aves import AZUL, BRANCA, passarinho

CONTORNO = "181425"
FERRO, FERRO_CLARO, FERRO_ESCURO = "5a6988", "8b9bb4", "3a4466"
OURO, OURO_CLARO = "feae34", "fee761"
QUADROS = 16


def _armacao(img):
    bloco(img, 2, 28, 21, 30, FERRO)
    bloco(img, 2, 28, 21, 28, FERRO_CLARO)
    bloco(img, 2, 9, 21, 10, FERRO)
    for i, (a, b) in enumerate(((3, 20), (5, 18), (8, 15))):
        bloco(img, a, 8 - 2 * i, b, 8 - 2 * i, FERRO)
        bloco(img, a, 7 - 2 * i, a + 1, 7 - 2 * i, FERRO_ESCURO)
        bloco(img, b - 1, 7 - 2 * i, b, 7 - 2 * i, FERRO_ESCURO)
    bloco(img, 10, 1, 13, 3, OURO)


def _barras(img, colunas):
    for x in colunas:
        bloco(img, x, 11, x, 27, FERRO_CLARO if x % 2 else FERRO)


def _cadeado(img, x, y):
    bloco(img, x + 1, y, x + 3, y, FERRO_CLARO)
    bloco(img, x, y + 1, x + 4, y + 4, OURO)
    bloco(img, x, y + 1, x + 4, y + 1, OURO_CLARO)
    ponto(img, x + 2, y + 3, CONTORNO)


def _presa(q):
    img = folha(24, 32)
    _armacao(img)
    pulo = [round(5 * abs(math.sin(math.pi * (q + desvio) / 8))) for desvio in (0, 4)]
    passarinho(img, 4 + q // 4, 23 - pulo[0], BRANCA, pulo[0] > 2)
    passarinho(img, 13 - (q + 3) // 5 % 3, 22 - pulo[1], AZUL, pulo[1] > 2)
    _barras(img, (2, 6, 10, 13, 17, 21))
    _cadeado(img, 9, 16)
    ponto(img, 10 + q % 4, 18, "ffffff")
    return contorna(img, CONTORNO)


def gaiola_presa():
    return tira([_presa(q) for q in range(QUADROS)])


def _abrindo(q):
    """A porta gira para o lado e o cadeado cai; no fim sobra a gaiola vazia, aberta."""
    img = folha(24, 32)
    _armacao(img)
    largura = max(0, 11 - q)
    _barras(img, (2, 21))
    for i in range(3):
        bloco(img, 6 + round(i * largura / 2), 11, 6 + round(i * largura / 2), 27, FERRO)
    bloco(img, 4, 11 + q // 6, 5, 27, FERRO_ESCURO)
    if q < 12:
        _cadeado(img, 9 + q // 3, min(23, 16 + q))
    ponto(img, 7 + q % 12, 27 - q // 5, "ead4aa")  # penas que ficaram
    return contorna(img, CONTORNO)


def gaiola_abrindo():
    return tira([_abrindo(q) for q in range(QUADROS)])


def _larga(q):
    """48x24 com o topo liso na linha 8, como o lustre: as mesmas medidas da mesma peca."""
    img = folha(48, 24)
    bloco(img, 1, 8, 46, 11, FERRO)
    bloco(img, 1, 8, 46, 8, FERRO_CLARO)
    bloco(img, 4, 20, 43, 21, FERRO)
    for i, cores in enumerate((BRANCA, AZUL, BRANCA)):
        pulo = round(2 * abs(math.sin(math.pi * (q + i * 5) / 8)))
        passarinho(img, 8 + 13 * i + (q + i * 3) // 6 % 3, 16 - pulo, cores, (q + i) % 4 < 2)
    for x in range(4, 44, 5):
        bloco(img, x, 12, x, 19, FERRO)
    bloco(img, 22, 5, 25, 7, OURO)
    ponto(img, 2 + q * 2, 8, "ffffff")
    return contorna(img, CONTORNO)


def gaiola_larga():
    return tira([_larga(q) for q in range(QUADROS)])
