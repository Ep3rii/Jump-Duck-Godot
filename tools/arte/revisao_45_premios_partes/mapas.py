"""Mapa de letras -> imagem RGBA (1 letra = 1 px; "." e transparente)."""
from PIL import Image
from pixelkit.paleta import hexc


def imagem_do_mapa(nome: str, mapa: list[str], cores: dict[str, str], tamanho: tuple[int, int]) -> Image.Image:
    """Pinta o mapa e recusa mapa de tamanho errado (uma letra a mais entortaria a tira)."""
    largura, altura = tamanho
    if len(mapa) != altura or any(len(linha) != largura for linha in mapa):
        raise ValueError("mapa %s com linhas %s (esperado %dx%d)"
                         % (nome, [len(linha) for linha in mapa], largura, altura))
    img = Image.new("RGBA", tamanho, (0, 0, 0, 0))
    celulas = [(x, y, letra) for y, linha in enumerate(mapa) for x, letra in enumerate(linha)]
    for x, y, letra in celulas:
        if letra != ".":
            img.putpixel((x, y), hexc(cores[letra]))
    return img


def lado_a_lado(quadros: list[Image.Image]) -> Image.Image:
    largura, altura = quadros[0].size
    img = Image.new("RGBA", (largura * len(quadros), altura), (0, 0, 0, 0))
    for i, quadro in enumerate(quadros):
        img.paste(quadro, (i * largura, 0))
    return img
