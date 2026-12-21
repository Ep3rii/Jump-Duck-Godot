"""Revisao de arte, lote 48: territorio do JACARE GIGANTE (fase 4, fase3.tscn).

  aqueduto.png                64x48, blocos de 16x16: tabuleiro, arco e pilar (scripts/objetos/passarela.gd)
  tronco_partido.png          16 quadros x 2 linhas de 16x16: as duas metades (tronco_boiando.gd)
  sombra_jacare.png           16 quadros de 88x36, silhueta do nado do chefe (sombra_jacare.gd)
  cenario/ossos.png           3 desenhos de 32x16; cenario/tronco_mordido.png: 2 desenhos de 32x16

Uso: python tools/arte/revisao_48_territorio.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_48_territorio_partes.aqueduto import aqueduto  # noqa: E402
from revisao_48_territorio_partes.rastros import (ossos, sombra, tronco_mordido,  # noqa: E402
                                                  tronco_partido)

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
AMPLIA = 4


def _abre(nome):
    return Image.open(os.path.join(ARTE, nome + ".png")).convert("RGBA")


def main():
    imagens = {"aqueduto": aqueduto(), "tronco_partido": tronco_partido(_abre("tronco_boiando")),
               "sombra_jacare": sombra(_abre("chefe_jacare")), "cenario/ossos": ossos(),
               "cenario/tronco_mordido": tronco_mordido()}
    previa = folha(352, sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("265c42"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem.crop((0, 0, min(352, imagem.width), imagem.height)), (0, y))
        y += imagem.height + 4
    previa.resize((previa.width * AMPLIA, previa.height * AMPLIA), 0).save(
        os.path.join(HERE, "saida", "revisao_48_territorio.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
