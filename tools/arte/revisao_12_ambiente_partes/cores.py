"""Cores do lote 12 (todas da Endesga 32; o modulo confere ao ser importado)."""
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA
from pixelkit.paleta import ENDESGA32


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


CONT = c(CONTORNO)            # 3e2731
CONT_F = c(CONTORNO_FOLHA)    # 193c3e
CONT_P = c(CONTORNO_PEDRA)    # 181425
CONT_B = c("124e89")          # contorno da bolha
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
AMAR_L, AMAR, LARANJA, LARANJA_E = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
BRANCO, CINZA_L, CINZA, CINZA_E, CINZA_EE = c("ffffff"), c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466")
ROSA_L, ROSA, ROSA_E = c("f6757a"), c("b55088"), c("68386c")
CIANO, AZUL, AZUL_E = c("2ce8f5"), c("0099db"), c("124e89")
PALHA_L, PALHA, MAD_L, MAD, MAD_E = c("ead4aa"), c("e4a672"), c("c28569"), c("b86f50"), c("733e39")
PELE_L = c("e8b796")
OLHO = c("262b44")            # olho da libelula

PALETA = set(ENDESGA32)
for _k, _v in list(globals().items()):
    if isinstance(_v, tuple) and len(_v) == 4 and _k.isupper():
        assert _v[:3] in PALETA, _k
