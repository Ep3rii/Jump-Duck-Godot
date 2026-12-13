"""Espantalho (cenario): chapeu de palha, cabeca de saco e camisa azul; a palha das mangas balanca."""
from fazenda_partes.camada import Camada, anima
from fazenda_partes.cores import (AMAR, CAMISA, CAMISA_L, CAMISA_S, CONT, MAD, MAD_L, MAD_S, PALHA,
                                  PALHA_L, VERM, VERM_S, c)

ESP_CORES = {"W": MAD_L, "w": MAD, "s": MAD_S, "P": PALHA_L, "p": PALHA, "a": AMAR,
             "B": CAMISA_L, "b": CAMISA, "k": CAMISA_S, "R": VERM, "r": VERM_S,
             "H": c("d77643"), "h": c("be4a2f"), "E": CONT, "X": c("181425")}
# chapeu de palha, cabeca de saco com olhos de botao e boca costurada, camisa azul com remendo
ESP_CABECA = [
    "....pPPp....",
    "...pPPPPp...",
    "...pPPPPp...",
    ".hHHHHHHHHh.",
    "hhhhhhhhhhhh",
    "...PPPPPP...",
    "...PXPPXp...",
    "...PPPPPp...",
    "...PEpEpp...",
    "....pppp....",
]
ESP_CORPO = [
    ".....ss.....",
    "BBBBBBBbbbbb",
    "BBBBBBBbbbbk",
    "kbbbbbbbbbkk",
    "...BBRrbb...",
    "...BBrRbb...",
    "...Bbbbbk...",
    "...bbbbkk...",
    "....pPPp....",
]
ESP_POSTE = ["Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws", "Ws"]
PALHA_MAO_E = ["Pp.", "pPp", ".p."]
PALHA_MAO_D = [".pP", "pPp", ".p."]


def espantalho():
    W, H = 24, 32
    x0 = 6
    camadas = [
        Camada(ESP_POSTE, ESP_CORES, x0 + 5, H - len(ESP_POSTE), CONT, base_aberta=True),
        Camada(PALHA_MAO_E, ESP_CORES, x0 - 3, 12, CONT, fase=0.0),
        Camada(PALHA_MAO_D, ESP_CORES, x0 + 12, 12, CONT, fase=0.5),
        Camada(ESP_CORPO, ESP_CORES, x0, 10, CONT),
        Camada(ESP_CABECA, ESP_CORES, x0, 1, CONT),
    ]
    return anima(W, H, camadas)
