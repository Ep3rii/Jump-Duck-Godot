"""Janela com veneziana e respiro do piso: 16 quadros, de fechado (0) a aberto (15)."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

CONTORNO = "181425"
PEDRA, PEDRA_CLARA, PEDRA_ESCURA = "5a6988", "8b9bb4", "3a4466"
MADEIRA, CLARO, ESCURO = "b86f50", "c28569", "733e39"
NOITE, NOITE_CLARA, ESTRELA = "124e89", "0099db", "ffffff"
QUADROS = 16
ESTRELAS = ((9, 9), (20, 13), (14, 22), (23, 27), (8, 29))


def _moldura(img):
    bloco(img, 1, 1, 30, 38, PEDRA)
    bloco(img, 1, 1, 30, 2, PEDRA_CLARA)
    bloco(img, 1, 1, 2, 38, PEDRA_CLARA)
    bloco(img, 1, 36, 30, 38, PEDRA_ESCURA)
    bloco(img, 0, 35, 31, 36, PEDRA_CLARA)
    bloco(img, 4, 4, 27, 34, CONTORNO)
    bloco(img, 5, 5, 26, 33, NOITE)
    bloco(img, 5, 28, 26, 33, NOITE_CLARA)


def _folha_da_janela(img, x0, x1):
    """Uma folha de ripas entre as colunas x0 e x1."""
    if x1 < x0:
        return
    bloco(img, x0, 5, x1, 33, MADEIRA)
    for y in range(7, 33, 4):
        bloco(img, x0, y, x1, y, CLARO)
        bloco(img, x0, y + 2, x1, y + 2, ESCURO)
    bloco(img, x0, 5, x0, 33, ESCURO)
    bloco(img, x1, 5, x1, 33, ESCURO)


def veneziana():
    """32x40: as duas folhas correm para os lados e mostram a noite."""
    quadros = []
    for q in range(QUADROS):
        img = folha(32, 40)
        _moldura(img)
        for x, y in ESTRELAS:
            ponto(img, x, y, ESTRELA)
        abertura = round(q * 8 / (QUADROS - 1))
        _folha_da_janela(img, 5, 15 - abertura)
        _folha_da_janela(img, 16 + abertura, 26)
        # o pino do trinco desce um pouco a cada quadro: nenhum quadro repete o anterior
        ponto(img, 2, 4 + 2 * q, "feae34")
        quadros.append(contorna(img, CONTORNO))
    return tira(quadros)


def respiro():
    """64x8: a grade no piso; as laminas viram e deixam ver o fundo."""
    quadros = []
    for q in range(QUADROS):
        img = folha(64, 8)
        bloco(img, 1, 1, 62, 6, PEDRA)
        bloco(img, 1, 1, 62, 1, PEDRA_CLARA)
        bloco(img, 3, 2, 60, 5, CONTORNO)
        for i, x in enumerate(range(4, 60, 7)):
            largura = 5 - round(4 * min(1.0, max(0.0, (q * 1.6 - i) / 16)))
            bloco(img, x, 2, x + largura, 5, PEDRA_ESCURA)
            bloco(img, x, 2, x + largura, 2, PEDRA_CLARA)
        ponto(img, 2 + 4 * q, 6, "feae34")
        quadros.append(contorna(img, CONTORNO))
    return tira(quadros)
