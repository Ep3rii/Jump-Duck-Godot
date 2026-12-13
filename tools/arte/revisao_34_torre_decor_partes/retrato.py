"""Retrato do Rei Gaviao em moldura de ouro, pendurado num prego por um arame."""
from revisao_34_torre_decor_partes.cores import (
    AZUL_ESC, BRANCO, CONT, CREME, FER_ESC, FER_LUZ, FER_PRETO, MAD, MAD_CLARA, MAD_LUZ, NOITE,
    OURO, OURO_ESC, OURO_LUZ, OURO_SOMBRA, VERM, VERM_ESC)
from revisao_34_torre_decor_partes.grade import G

RETRATO = [
    "................",
    "......c.c.c.....",
    "......cCcCc.....",
    "......ccccc.....",
    ".....hHHHHHh....",
    "....hHHHLLLHb...",
    "....hHHHewLLbb..",
    "....hHHHLLLLbBB.",
    "....hhHHHLLLbB..",
    ".....hhHHLLL.B..",
    ".....hhHHpLL....",
    "....rhhHppppr...",
    "...rrrhpppppprr.",
    "..rrrrrppppprrr.",
    ".rrRrrrrpppprrRr",
    "rrrRrrrrpcpprrrR",
    "rrrrRrrrrpprrrrr",
    "rrrrrrrrrrrrrrrr",
]


def retrato_rei():
    g = G(24, 30)
    # moldura de ouro (luz em cima/esquerda) com o canto claro
    g.rect(1, 4, 22, 28, OURO)
    g.rect(21, 4, 22, 28, OURO_ESC)
    g.rect(1, 27, 22, 28, OURO_ESC)
    g.rect(1, 4, 22, 4, OURO_LUZ)
    g.rect(1, 4, 1, 28, OURO_LUZ)
    g.rect(3, 6, 20, 25, OURO_SOMBRA)            # chanfro de dentro
    # tela: fundo azul com cantos escuros e o retrato
    g.rect(4, 7, 19, 24, AZUL_ESC)
    for x, y in ((4, 7), (5, 7), (4, 8), (19, 7), (18, 7), (19, 8)):
        g.put(x, y, FER_PRETO)
    g.mapa(4, 7, RETRATO, {"c": OURO, "C": OURO_LUZ, "h": MAD, "H": MAD_LUZ, "L": MAD_CLARA,
                           "e": NOITE, "w": BRANCO, "b": OURO, "B": OURO_ESC, "p": CREME,
                           "r": VERM, "R": VERM_ESC})
    for x, y in ((2, 5), (21, 5), (2, 27), (21, 27)):   # rosetas nos cantos
        g.put(x, y, OURO_LUZ)
    g.rect(9, 26, 14, 27, CREME)                  # plaquinha
    g.put(10, 26, MAD)
    g.put(12, 26, MAD)
    g.put(13, 27, MAD)
    g.contorna(CONT)
    # arame do prego aos cantos de cima (sem contorno) e o prego
    g.linha(12, 0, 4, 3, FER_LUZ)
    g.linha(12, 0, 19, 3, FER_LUZ)
    g.put(12, 0, FER_ESC)
    return g
