"""Cores (Endesga 32) e operacoes de desenho em pixel das pecas da aldeia de palafitas."""
from PIL import Image

VAZIO = (0, 0, 0, 0)
CONTORNO, ESCURO, MADEIRA, CLARO, BRILHO = "3e2731", "733e39", "b86f50", "c28569", "e4a672"
MUSGO, MUSGO_CLARO = "265c42", "3e8948"
FERRO, FERRO_ESCURO = "5a6988", "262b44"
LUZ, LUZ_CLARA, BRASA = "feae34", "fee761", "f77622"
PALHA, PALHA_CLARA = "e4a672", "ead4aa"


def cor(hexa):
    return tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def folha(largura, altura):
    return Image.new("RGBA", (largura, altura), VAZIO)


def bloco(img, x0, y0, x1, y1, hexa):
    """Retangulo cheio, com as duas pontas inclusas."""
    img.paste(cor(hexa), (x0, y0, x1 + 1, y1 + 1))


def ponto(img, x, y, hexa):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), cor(hexa))


def contorna(img, hexa=CONTORNO):
    """Anel de 1 px em volta do que ja esta pintado."""
    cheios = {(x, y) for x in range(img.width) for y in range(img.height) if img.getpixel((x, y))[3]}
    vizinhos = {(x + dx, y + dy) for x, y in cheios for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    for x, y in vizinhos - cheios:
        ponto(img, x, y, hexa)
    return img


def tira(quadros):
    saida = folha(quadros[0].width * len(quadros), quadros[0].height)
    for i, quadro in enumerate(quadros):
        saida.paste(quadro, (i * quadro.width, 0))
    return saida
