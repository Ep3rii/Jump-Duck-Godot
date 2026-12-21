"""Revisao de arte, lote 50: A SALA DO TRONO (fase 6, fase5.tscn).

  barril_rolando.png    16 quadros de 16x16: a tampa redonda girando (scripts/objetos/barril_rolando.gd)
  parede_fragil.png     16 quadros de 16x16: 0 rachada .. 15 entulho (scripts/objetos/parede_fragil.gd)
  mesa_banquete.png     64x48, blocos de 16x16: tampo, toalha e pernas (passarela.gd, estilo "mesa")
  cenario/cadeira.png   2 desenhos de 16x32 (decoracao.gd tipo Cadeira)
  cenario/fonte.png     16 quadros de 48x48: a fonte do claustro (decoracao.gd tipo Fonte)

Uso: python tools/arte/revisao_50_trono.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402
from revisao_50_trono_partes.barril import barril_rolando, parede_fragil  # noqa: E402
from revisao_50_trono_partes.salao import cadeira, fonte, mesa_banquete  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
AMPLIA = 4
LARGURA_PREVIA = 768


def main():
    imagens = {"barril_rolando": barril_rolando(), "parede_fragil": parede_fragil(),
               "mesa_banquete": mesa_banquete(), "cenario/cadeira": cadeira(), "cenario/fonte": fonte()}
    previa = folha(LARGURA_PREVIA, sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem.crop((0, 0, min(LARGURA_PREVIA, imagem.width), imagem.height)), (0, y))
        y += imagem.height + 4
    previa.resize((previa.width * AMPLIA, previa.height * AMPLIA), 0).save(
        os.path.join(HERE, "saida", "revisao_50_trono.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
