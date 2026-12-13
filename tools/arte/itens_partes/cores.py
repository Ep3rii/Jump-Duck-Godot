"""Cores dos itens (Endesga 32) e o leitor de mapas de texto."""
from pixelkit.paleta import hexc

OURO, OURO_LUZ, OURO_S, OURO_ESC = hexc("ffd23f"), hexc("fff0a0"), hexc("e0a81f"), hexc("8a5a00")
# flor (Endesga 32)
F_CONT, F_PET_L, F_PET, F_PET_S = hexc("3e2731"), hexc("f6757a"), hexc("ff0044"), hexc("a22633")
F_VERDE_L, F_VERDE, F_VERDE_ESC = hexc("63c74d"), hexc("3e8948"), hexc("265c42")


def celulas(mapa):
    """(x, y, letra) de cada pixel de um mapa de texto, linha a linha."""
    return ((x, y, ch) for y, linha in enumerate(mapa) for x, ch in enumerate(linha))
