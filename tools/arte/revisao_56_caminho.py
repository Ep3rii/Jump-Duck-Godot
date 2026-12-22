"""Revisao de arte, lote 56: O CAMINHO alongado (fase 2, fase1.tscn).

  carroca.png        16 quadros de 50x33: as rodas dao uma volta (carroca.gd)
  balanco_ponte.png  16 quadros de 48x24: a tabua pendurada, com o tampo na linha 8 (lustre.gd)
  corda_elo.png      2 pedacos de 4x4 da corda (lustre.gd)
  cabo_ponte.png     3 pecas de 16x16: ponta e meio do poste, e o cabo (cabo_da_ponte.gd)
  raizes_toca.png    3 desenhos de 16x24 (raizes_da_toca.gd)
  facho_sol.png      16 quadros de 16x16: luz em quadriculado (facho_de_sol.gd)
  arvore_oca.png     5 blocos de 16x16 (arvore_oca.gd)
  lama_funda.png     16 quadros de 16x14 (lama_funda.gd)

Uso: python tools/arte/revisao_56_caminho.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_56_caminho_partes import estrada, toca  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
PECAS = {
    "carroca": estrada.carroca, "balanco_ponte": estrada.balanco_ponte, "corda_elo": estrada.corda_elo,
    "cabo_ponte": estrada.cabo_ponte, "raizes_toca": toca.raizes_toca, "facho_sol": toca.facho_sol,
    "arvore_oca": toca.arvore_oca, "lama_funda": toca.lama_funda,
}


def _grava_previa(imagens):
    previa = folha(400, sum(img.height + 4 for img in imagens.values()))
    previa.paste(cor("3e8948"), (0, 0, previa.width, previa.height))
    y = 2
    for img in imagens.values():
        previa.alpha_composite(img.crop((0, 0, min(img.width, 400), img.height)), (0, y))
        y += img.height + 4
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_56_caminho.png"))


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
