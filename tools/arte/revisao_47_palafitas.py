"""Revisao de arte, lote 47: aldeia de palafitas e canal escuro do BREJO (fase 3, fase2.tscn).

  passarela.png            64x48, blocos de 16x16: linha 0 tabuas (esquerda, meio, musgo, direita),
                           1 telhado de palha, 2 estaca (lisa, com musgo). scripts/objetos/passarela.gd
  tabua_podre.png          16 quadros x 2 linhas de 16x16: rachando e se desfazendo (plataforma_cai.gd)
  cenario/casa_palafita.png  2 desenhos de 80x64: casa inteira e so as paredes
  cenario/lampiao.png      16 quadros de 16x32
  cenario/vagalumes.png    16 quadros de 32x24

Uso: python tools/arte/revisao_47_palafitas.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.casa import casa  # noqa: E402
from revisao_47_palafitas_partes.luzes import lampiao, vagalumes  # noqa: E402
from revisao_47_palafitas_partes.passarela import passarela, tabua_podre  # noqa: E402
from revisao_47_palafitas_partes.tinta import cor, folha  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
PECAS = {"passarela": passarela, "tabua_podre": tabua_podre, "cenario/casa_palafita": casa,
         "cenario/lampiao": lampiao, "cenario/vagalumes": vagalumes}
AMPLIA = 4


def main():
    imagens = {nome: desenha() for nome, desenha in PECAS.items()}
    previa = folha(max(i.width for i in imagens.values()), sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem, (0, y))
        y += imagem.height + 4
    os.makedirs(os.path.join(HERE, "saida"), exist_ok=True)
    previa.resize((previa.width * AMPLIA, previa.height * AMPLIA), 0).save(
        os.path.join(HERE, "saida", "revisao_47_palafitas.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
