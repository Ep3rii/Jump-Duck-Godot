"""Revisao de arte, lote 49: o CORREDOR DO REI (fase 5, fase4.tscn).

  lustre.png          16 quadros de 48x24: aro de ferro com velas (scripts/objetos/lustre.gd)
  lustre_elo.png      2 desenhos de 4x4: elo da corrente de frente e de lado
  grade_levadica.png  16 quadros de 16x48: 0 fechada .. 15 erguida (porta.gd, estilo_grade)

Uso: python tools/arte/revisao_49_corredor.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_49_corredor_partes.grade import grade_levadica  # noqa: E402
from revisao_49_corredor_partes.lustre import lustre, lustre_elo  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
AMPLIA = 4
LARGURA_PREVIA = 768


def main():
    imagens = {"lustre": lustre(), "lustre_elo": lustre_elo(), "grade_levadica": grade_levadica()}
    previa = folha(LARGURA_PREVIA, sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem.crop((0, 0, min(LARGURA_PREVIA, imagem.width), imagem.height)), (0, y))
        y += imagem.height + 4
    previa.resize((previa.width * AMPLIA, previa.height * AMPLIA), 0).save(
        os.path.join(HERE, "saida", "revisao_49_corredor.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
