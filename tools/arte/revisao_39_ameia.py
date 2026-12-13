"""Revisao de arte, lote 39: a AMEIA do terraco da torre (fase 10 a ceu aberto, pedido 2026-12-13).

Peca (gravada com --salvar em assets/sprites/arte/cenario/, 1 px do arquivo = 1 px do jogo):
  ameia.png  32x24  2 desenhos de 16x24 lado a lado (inteira; lascada no canto, com musgo).
             Decoracao de chao tipo Ameia (decoracao.gd 37, TorreDecoracao.TORRE_CHAO): origem no
             meio da base; parada (o desenho sai pela posicao). Pedra da torre, contorno 262b44.

Uso: python tools/arte/revisao_39_ameia.py [--salvar]
     previa ampliada em tools/arte/saida/revisao_39.png"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.paleta import ENDESGA32, hexc  # noqa: E402
from revisao_39_ameia_partes.desenhos import ALTURA, AMEIAS, CORES, LARGURA  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
DESTINO = os.path.join(ROOT, "assets", "sprites", "arte", "cenario", "ameia.png")
PREVIA = os.path.join(HERE, "saida", "revisao_39.png")


def _pinta(img, i, nome, mapa):
    if len(mapa) != ALTURA or any(len(linha) != LARGURA for linha in mapa):
        raise ValueError("ameia %s fora de %dx%d" % (nome, LARGURA, ALTURA))
    celulas = [(x, y, c) for y, linha in enumerate(mapa) for x, c in enumerate(linha) if c != "."]
    for x, y, c in celulas:
        img.putpixel((i * LARGURA + x, y), hexc(CORES[c]))


def tira():
    img = Image.new("RGBA", (LARGURA * len(AMEIAS), ALTURA), (0, 0, 0, 0))
    for i, (nome, mapa) in enumerate(AMEIAS):
        _pinta(img, i, nome, mapa)
    paleta = {tuple(c) for c in ENDESGA32}
    pixels = [img.getpixel((x, y)) for y in range(img.height) for x in range(img.width)]
    fora = {c[:3] for c in pixels if c[3] and c[:3] not in paleta}
    if fora:
        raise ValueError("cores fora da Endesga 32: %s" % sorted(fora))
    return img


def main():
    img = tira()
    os.makedirs(os.path.dirname(PREVIA), exist_ok=True)
    fundo = Image.new("RGBA", img.size, hexc("f77622"))
    fundo.alpha_composite(img)
    fundo.resize((img.width * 8, img.height * 8), Image.NEAREST).save(PREVIA)
    print("previa em", PREVIA)
    if "--salvar" in sys.argv:
        img.save(DESTINO)
        print("salvo em assets/sprites/arte/cenario/ameia.png")


if __name__ == "__main__":
    main()
