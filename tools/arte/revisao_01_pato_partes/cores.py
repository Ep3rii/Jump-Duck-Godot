"""Medidas do quadro e cores do pato (todas conferidas contra a Endesga 32 ao importar)."""
from pixelkit.contorno import CONTORNO_HEROI
from pixelkit.paleta import ENDESGA32

N = 16
S = 16  # lado do quadro


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {tuple(p) + (255,) for p in ENDESGA32}
A = c(CONTORNO_HEROI)            # contorno do pato
B, G = c("ffffff"), c("c0cbdc")  # pena e sombra
OLHO = c("181425")
E, F = c("feae34"), c("f77622")  # pe/bico claro e escuro
D = c("be4a2f")                  # contorno do bico
BOCA = c("a22633")
# enfeites (flor, buque, estrelas, suor)
VERDE, VERDE_ESC, FOLHA_CONT = c("63c74d"), c("3e8948"), c("193c3e")
ROSA, VERM, VERM_ESC, AMAR, AMAR_CL = c("f6757a"), c("e43b44"), c("a22633"), c("feae34"), c("fee761")
AZUL_CL, AGUA = c("2ce8f5"), c("0099db")
CINZA, CINZA_ESC = c("8b9bb4"), c("5a6988")
for _k in (A, B, G, OLHO, E, F, D, BOCA, VERDE, VERDE_ESC, FOLHA_CONT, ROSA, VERM, VERM_ESC, AMAR,
           AMAR_CL, AZUL_CL, AGUA, CINZA, CINZA_ESC):
    assert _k in PAL, _k

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
