"""Cores da cutscene e da Pata (todas da Endesga 32; luz de cima/esquerda)."""
from pixelkit.paleta import ENDESGA32

PAL = set(ENDESGA32)


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


CONT_H = c("262b44")    # contorno do heroi (pato e Pata)
CONT = c("3e2731")      # bichos, itens e objetos
CONT_F = c("193c3e")    # vegetacao
BRANCO, SOMBRA, SOMBRA2 = c("ffffff"), c("c0cbdc"), c("8b9bb4")
OLHO = c("181425")
BICO, BICO_E, BICO_C = c("feae34"), c("f77622"), c("be4a2f")
PE, PE_E = c("feae34"), c("f77622")
LACO_L, LACO, LACO_E = c("f6757a"), c("e43b44"), c("a22633")
BOCHECHA = c("f6757a")
VERM_L, VERM, VERM_E = c("f6757a"), c("e43b44"), c("a22633")
AMAR_L, AMAR, LARANJA = c("fee761"), c("feae34"), c("f77622")
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
