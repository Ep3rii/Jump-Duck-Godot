"""Revisao de arte, lote 59: O TOPO DA TORRE refeito (fase 10, fase_final.tscn).

  ave_branca.png, ave_azul.png   16 quadros de 16x16: as aves do bando, dorso na linha 5 (bando.gd, revoada.gd)
  gaiola_presa.png               16 quadros de 24x32: fechada, com as aves pulando (gaiola_presa.gd)
  gaiola_abrindo.png             16 quadros de 24x32: o cadeado cai e a porta abre
  gaiola_larga.png               16 quadros de 48x24: a gaiola que serve de plataforma (lustre.gd)
  telhado_fraco.png              16 quadros de 16x16: telha podre inteira (0) e furando (telhado_fraco.gd)
  viveiro_grade.png, viveiro_teto.png   16x16, estaticas, emendam na horizontal (viveiro_ferro.gd)

Uso: python tools/arte/revisao_59_topo.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_59_topo_partes import aves, gaiolas, telhados  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
PECAS = {
    "ave_branca": aves.ave_branca, "ave_azul": aves.ave_azul, "gaiola_presa": gaiolas.gaiola_presa,
    "gaiola_abrindo": gaiolas.gaiola_abrindo, "gaiola_larga": gaiolas.gaiola_larga,
    "telhado_fraco": telhados.telhado_fraco, "viveiro_grade": telhados.viveiro_grade,
    "viveiro_teto": telhados.viveiro_teto,
}


def _grava_previa(imagens):
    previa = folha(400, sum(img.height + 4 for img in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 2
    for img in imagens.values():
        previa.alpha_composite(img.crop((0, 0, min(img.width, 400), img.height)), (0, y))
        y += img.height + 4
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_59_topo.png"))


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
