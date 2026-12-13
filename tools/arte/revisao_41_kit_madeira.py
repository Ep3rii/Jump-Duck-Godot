"""Revisao de arte, lote 41: o kit de interface em MADEIRA (menu novo do mapa da aventura, pedido
2026-12-13: cores, espacamento e apresentacao dos menus).

Peca: assets/sprites/arte/ui/kit_ui.png (288x24, as mesmas pecas de 9-slice de
revisao_10_ui.py): so troca as cores verdes pelas de madeira (revisao_41_kit_madeira_partes/
troca.py). Rodar o revisao_10_ui.py --salvar traz de volta o kit verde; depois dele, rode este.
Idempotente: as cores de madeira nao estao na tabela de troca.

Uso: python tools/arte/revisao_41_kit_madeira.py [--salvar]
     previa ampliada em tools/arte/saida/revisao_41.png"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_41_kit_madeira_partes.troca import troca_pixel  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
KIT = os.path.join(ROOT, "assets", "sprites", "arte", "ui", "kit_ui.png")
PREVIA = os.path.join(HERE, "saida", "revisao_41.png")


def kit_de_madeira():
    img = Image.open(KIT).convert("RGBA")
    for y in range(img.height):
        for x in range(img.width):
            img.putpixel((x, y), troca_pixel(img.getpixel((x, y))))
    return img


def main():
    img = kit_de_madeira()
    os.makedirs(os.path.dirname(PREVIA), exist_ok=True)
    fundo = Image.new("RGBA", img.size, (234, 212, 170, 255))
    fundo.alpha_composite(img)
    fundo.resize((img.width * 4, img.height * 4), Image.NEAREST).save(PREVIA)
    print("previa em", PREVIA)
    if "--salvar" in sys.argv:
        img.save(KIT)
        print("salvo em assets/sprites/arte/ui/kit_ui.png")


if __name__ == "__main__":
    main()
