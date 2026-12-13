"""Paleta (Endesga 32) e cores das pecas da fazenda (luz de cima/esquerda)."""

PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = set(c(h) for h in PALETA)
assert all(len(h) == 6 for h in PALETA) and len(PAL) == 32

CONT = c("3e2731")                                  # contorno da madeira / tinta escura
MAD_L, MAD, MAD_S = c("c28569"), c("b86f50"), c("733e39")   # as mesmas da cerca
FOLHA_CONT = c("193c3e")                            # contorno das plantas (como a copa)
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
AMAR_L, AMAR, LARANJA = c("fee761"), c("feae34"), c("f77622")
CENOURA_C = c("be4a2f")
PALHA_L, PALHA = c("ead4aa"), c("e4a672")
TERRA_L, TERRA = c("b86f50"), c("733e39")
BRANCO, CINZA_L, CINZA = c("ffffff"), c("c0cbdc"), c("8b9bb4")
VERM_L, VERM, VERM_S = c("f6757a"), c("ff0044"), c("a22633")
ROSA_L, ROSA, ROSA_S = c("f6757a"), c("b55088"), c("68386c")
AZUL_L, AZUL, AZUL_S = c("2ce8f5"), c("0099db"), c("124e89")
PAPEL_L, PAPEL = c("e8b796"), c("c28569")
LACO_L, LACO = c("e43b44"), c("a22633")
CAMISA_L, CAMISA, CAMISA_S = c("0099db"), c("124e89"), c("262b44")
