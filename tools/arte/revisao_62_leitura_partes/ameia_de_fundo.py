"""Ameia de fundo: os mesmos 2 desenhos de revisao_39, dois tons mais escuros. A clara fica so para a que
segura o pato e o abriga do vento (ameia_abrigo.gd)."""
from PIL import Image

from pixelkit.paleta import hexc
from revisao_39_ameia_partes.desenhos import ALTURA, AMEIAS, LARGURA

CORES_DE_FUNDO = {
    "O": "262b44",  # contorno
    "L": "5a6988",  # topo e quina iluminados
    "S": "3a4466",  # face da pedra
    "D": "262b44",  # sombra
    "J": "262b44",  # rejunte
    "g": "265c42",  # musgo
}


def ameia_de_fundo_tira():
    img = Image.new("RGBA", (LARGURA * len(AMEIAS), ALTURA), (0, 0, 0, 0))
    for i, (_, mapa) in enumerate(AMEIAS):
        pontos = [(x, y, letra) for y, linha in enumerate(mapa) for x, letra in enumerate(linha) if letra != "."]
        for x, y, letra in pontos:
            img.putpixel((i * LARGURA + x, y), hexc(CORES_DE_FUNDO[letra]))
    return img
