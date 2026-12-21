"""Revisao de arte, lote 51: A ESCADARIA (fase 7, fase6.tscn).

  contrapeso_prato.png    48x8: prato do contrapeso (scripts/objetos/contrapeso.gd)
  contrapeso_roldana.png  16 quadros de 16x16: a roldana girando
  relogio_estrado.png     32x8: estrado da roda (scripts/objetos/roda_relogio.gd)
  relogio_roda.png        16 quadros de 136x136; relogio_roda_pequena.png: 16 quadros de 72x72
  sino.png                16 quadros de 40x32: o balanco (scripts/objetos/sino.gd)

Uso: python tools/arte/revisao_51_escadaria.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_51_escadaria_partes.pecas import estrado, roldana, sino  # noqa: E402
from revisao_51_escadaria_partes.relogio import roda  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
LARGURA_PREVIA, AMPLIA = 640, 3


def main():
    imagens = {"contrapeso_prato": estrado(48), "contrapeso_roldana": roldana(), "relogio_estrado": estrado(32),
               "relogio_roda": roda(136), "relogio_roda_pequena": roda(72), "sino": sino()}
    previa = folha(LARGURA_PREVIA, sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem.crop((0, 0, min(LARGURA_PREVIA, imagem.width), imagem.height)), (0, y))
        y += imagem.height + 4
    previa.resize((previa.width * AMPLIA, previa.height * AMPLIA), 0).save(
        os.path.join(HERE, "saida", "revisao_51_escadaria.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
