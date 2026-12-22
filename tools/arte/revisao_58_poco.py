"""Revisao de arte, lote 58: O POCO ALTO refeito (fase 9, fase8.tscn).

  bica.png           16x16, estatica: de onde a agua cai (baldes_bica.gd e roda_dagua.gd)
  jorro.png          16 quadros de 8x16: a queda d'agua, empilhavel
  balde.png          16 quadros de 32x24: de vazio a cheio, com a borda na linha 0 (baldes_bica.gd)
  roda_dagua.png     16 quadros de 128x128 (roda_dagua.gd)
  bolsao_ar.png      16 quadros de 16x16: o ar preso no teto (bolsao_de_ar.gd)
  cenario/tocha_apagada.png   8x16, estatica: a tocha que a agua cobriu (tocha_decoracao.gd)

Uso: python tools/arte/revisao_58_poco.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_58_poco_partes import agua_corrente, roda  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
PECAS = {
    "bica": agua_corrente.bica, "jorro": agua_corrente.jorro, "balde": agua_corrente.balde,
    "bolsao_ar": agua_corrente.bolsao_ar, "cenario/tocha_apagada": agua_corrente.tocha_apagada,
    "roda_dagua": roda.roda_dagua,
}


def _grava_previa(imagens):
    previa = folha(400, sum(img.height + 4 for img in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 2
    for img in imagens.values():
        previa.alpha_composite(img.crop((0, 0, min(img.width, 400), img.height)), (0, y))
        y += img.height + 4
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_58_poco.png"))


def main():
    imagens = {nome: desenha() for nome, desenha in PECAS.items()}
    _grava_previa(imagens)
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
