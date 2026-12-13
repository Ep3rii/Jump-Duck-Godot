"""Cores do portao do topo (so Endesga 32: c() recusa cor fora da paleta)."""
from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA
from pixelkit.paleta import ENDESGA32

PAL = set(ENDESGA32)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


ESC = c(CONTORNO_PEDRA)                                # contorno e o escuro do corredor
REJ = c("262b44")                                      # rejunte / ferro na sombra
P_SOMBRA, PEDRA, P_LUZ, P_BRILHO = c("3a4466"), c("5a6988"), c("8b9bb4"), c("c0cbdc")
LINHA_MAD = c(CONTORNO)                                # 3e2731
MAD_LUZ, MAD, MAD_SOMBRA = c("c28569"), c("b86f50"), c("733e39")
OURO = [c("fee761"), c("feae34"), c("f77622"), c("be4a2f")]
BRANCO = c("ffffff")
RUBI, RUBI_LUZ, RUBI_SOMBRA = c("e43b44"), c("ff0044"), c("a22633")

# escurece um tom (folha girando para longe da luz)
ESCURECE = {MAD_LUZ: MAD, MAD: MAD_SOMBRA, MAD_SOMBRA: LINHA_MAD, LINHA_MAD: ESC,
            P_BRILHO: P_LUZ, P_LUZ: PEDRA, PEDRA: P_SOMBRA, P_SOMBRA: REJ, REJ: ESC,
            OURO[0]: OURO[1], OURO[1]: OURO[2], OURO[2]: OURO[3], OURO[3]: MAD_SOMBRA,
            BRANCO: P_BRILHO}

# corredor atras das folhas: tons quentes apagados da portinha distante e o tapete da torre
MAD_FUNDO = c("3e2731")
TAP, TAP_SOMBRA, TAP_BEIRA = c("a22633"), c("3e2731"), c("be4a2f")
