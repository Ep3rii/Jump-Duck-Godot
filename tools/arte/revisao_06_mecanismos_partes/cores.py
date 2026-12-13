"""Cores (Endesga 32) e medida comum do lote 6: contornos por familia e tons de cada material."""
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA
from pixelkit.paleta import ENDESGA32

N = 16   # toda animacao do lote tem 16 desenhos


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {tuple(p[:3]) if not isinstance(p, str) else tuple(c(p)[:3]) for p in ENDESGA32}

CONT = c(CONTORNO)            # 3e2731 objetos, madeira, terra
FOLHA_C = c(CONTORNO_FOLHA)   # 193c3e vegetacao
PEDRA_C = c(CONTORNO_PEDRA)   # 181425 pedra da torre
MAD_L, MAD, MAD_S = c("d77643"), c("b86f50"), c("733e39")
MAD_BRILHO = c("e4a672")      # o brilho que corre pela tabua da dica
P_L, P_M, P_S, P_D, P_DD = c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466"), c("262b44")
OURO_L, OURO, OURO_S, OURO_D = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
VERM_L, VERM, VERM_S = c("f6757a"), c("e43b44"), c("a22633")
BRANCO = c("ffffff")
TABOA, TABOA_L = c("733e39"), c("b86f50")
