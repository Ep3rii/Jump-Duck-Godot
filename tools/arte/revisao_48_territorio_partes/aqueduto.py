"""Aqueduto em ruinas em blocos de 16x16 (64x48, mesmo arranjo da passarela.png)."""
from revisao_47_palafitas_partes.tinta import MUSGO, MUSGO_CLARO, bloco, folha, ponto

T = 16
FUNDO, SOMBRA, PEDRA, CLARA, BRILHO = "181425", "3a4466", "5a6988", "8b9bb4", "c0cbdc"


def _tijolos(img, x, y, altura, desloca):
    """Fiadas de 5 px com juntas alternadas."""
    bloco(img, x, y, x + T - 1, y + altura - 1, PEDRA)
    for fiada in range(0, altura, 5):
        bloco(img, x, y + fiada, x + T - 1, y + fiada, CLARA)
        base = min(y + fiada + 4, y + altura - 1)
        bloco(img, x, base, x + T - 1, base, SOMBRA)
        junta = x + (desloca + fiada // 5 * 8) % T
        bloco(img, junta, y + fiada, junta, base, SOMBRA)


def _tabuleiro(img, coluna):
    x = coluna * T
    _tijolos(img, x, 1, 14, 4)
    bloco(img, x, 0, x + T - 1, 0, FUNDO)
    bloco(img, x, 1, x + T - 1, 2, BRILHO)
    bloco(img, x, 15, x + T - 1, 15, FUNDO)


def _quebrado(img, x, sentido):
    """Ponta partida: degraus irregulares no lugar da borda reta."""
    for y, falta in enumerate((1, 1, 0, 0, 2, 3, 2, 1, 1, 3, 4, 4, 2, 1, 2, 3)):
        for i in range(falta):
            img.putpixel((x + sentido * i, y), (0, 0, 0, 0))
        ponto(img, x + sentido * falta, y, FUNDO)


def _arco(img, coluna, alturas):
    """alturas[i] = quantos px de pedra pendem do tabuleiro na coluna i do bloco."""
    x, bloco_de_pedra = coluna * T, folha(T, T)
    _tijolos(bloco_de_pedra, 0, 0, T, 4)
    for i, altura in enumerate(alturas):
        for y in range(altura):
            img.putpixel((x + i, T + y), bloco_de_pedra.getpixel((i, y)))
        ponto(img, x + i, T + altura, FUNDO)


def _pilar(img, coluna, com_musgo):
    x, y = coluna * T, 2 * T
    _tijolos(img, x, y, T, 10)
    bloco(img, x, y, x, y + T - 1, FUNDO)
    bloco(img, x + T - 1, y, x + T - 1, y + T - 1, FUNDO)
    bloco(img, x + 1, y, x + 1, y + T - 1, CLARA)
    if com_musgo:
        bloco(img, x + 2, y + 5, x + 6, y + 10, MUSGO)
        bloco(img, x + 2, y + 5, x + 4, y + 6, MUSGO_CLARO)


def aqueduto():
    """Linha 0 tabuleiro (ponta, meio, meio com musgo, ponta), 1 arco (esquerda, fecho, direita),
    2 pilar (liso, com musgo)."""
    img = folha(4 * T, 3 * T)
    for coluna in range(4):
        _tabuleiro(img, coluna)
    for x in (33, 34, 35, 38, 39, 43, 44, 45, 46):
        bloco(img, x, 0, x, 1 + x % 3, MUSGO_CLARO if x % 2 else MUSGO)
    _quebrado(img, 0, 1)
    _quebrado(img, 4 * T - 1, -1)
    curva = [15, 14, 12, 11, 10, 9, 8, 7, 6, 6, 5, 5, 4, 4, 3, 3]
    _arco(img, 0, curva)
    _arco(img, 1, [3] * 6 + [5] * 4 + [3] * 6)
    _arco(img, 2, curva[::-1])
    _pilar(img, 0, False)
    _pilar(img, 1, True)
    return img
