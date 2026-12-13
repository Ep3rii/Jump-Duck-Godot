"""Revisao de arte, lote 36: icones da tela FASES (pedido 2026-12-13).

Peca (gravada com --salvar em assets/sprites/arte/ui/, 1 px do arquivo = 1 px do jogo):
  icones_fases.png  99x9  11 quadros de 9x9 lado a lado: um por fase, na ordem de
                    scripts/nucleo/game/lista_fases.gd (fazenda, caminho, brejo, jacare, corredor,
                    trono, escadaria, vento, poco, topo), e o 11o, o cadeado das fases trancadas.
  medalha.png       9x9   a medalha de tempo (fase terminada ate o tempo-alvo), na tela de
                    resultado e na tela FASES.
Icones parados (nao sao animacao): 9x9 cabe na linha de 11 px dos botoes, como a estrela_mini.
Contorno de 1 px 181425 em volta de cada desenho; so cores da Endesga 32.

Uso: python tools/arte/revisao_36_icones_fases.py [--salvar]
     previa ampliada em tools/arte/saida/revisao_36.png"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.paleta import ENDESGA32, hexc  # noqa: E402
from revisao_36_icones_fases_partes.desenhos import CORES, ICONES, LADO, MEDALHA  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
DESTINO = os.path.join(ROOT, "assets", "sprites", "arte", "ui", "icones_fases.png")
DESTINO_MEDALHA = os.path.join(ROOT, "assets", "sprites", "arte", "ui", "medalha.png")
PREVIA = os.path.join(HERE, "saida", "revisao_36.png")


def _pinta_icone(img, i, nome, mapa):
    """Pinta o icone i (mapa de letras de LADO x LADO) na tira."""
    if len(mapa) != LADO or any(len(linha) != LADO for linha in mapa):
        raise ValueError("icone %s fora de %dx%d" % (nome, LADO, LADO))
    celulas = [(x, y, letra) for y, linha in enumerate(mapa) for x, letra in enumerate(linha)]
    for x, y, letra in celulas:
        if letra != ".":
            img.putpixel((i * LADO + x, y), hexc(CORES[letra]))


def tira():
    """Os 11 icones lado a lado (RGBA). Confere o tamanho de cada mapa e a paleta."""
    img = Image.new("RGBA", (LADO * len(ICONES), LADO), (0, 0, 0, 0))
    for i, (nome, mapa) in enumerate(ICONES):
        _pinta_icone(img, i, nome, mapa)
    paleta = {tuple(c) for c in ENDESGA32}
    pixels = [img.getpixel((x, y)) for y in range(img.height) for x in range(img.width)]
    fora = {c[:3] for c in pixels if c[3] and c[:3] not in paleta}
    if fora:
        raise ValueError("cores fora da Endesga 32: %s" % sorted(fora))
    return img


def main():
    img = tira()
    os.makedirs(os.path.dirname(PREVIA), exist_ok=True)
    fundo = Image.new("RGBA", img.size, hexc("3a4466"))
    fundo.alpha_composite(img)
    fundo.resize((img.width * 8, img.height * 8), Image.NEAREST).save(PREVIA)
    print("previa em", PREVIA)
    medalha = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0))
    _pinta_icone(medalha, 0, "medalha", MEDALHA)
    if "--salvar" in sys.argv:
        img.save(DESTINO)
        medalha.save(DESTINO_MEDALHA)
        print("salvo em assets/sprites/arte/ui/: icones_fases.png e medalha.png")


if __name__ == "__main__":
    main()
