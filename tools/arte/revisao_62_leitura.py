"""Revisao de arte, lote 62: pecas que se confundiam com o fundo (inspecao de 2026-12-22).

  corvo.png                1248x27  as 48 poses de revisao_40, com o dorso e as asas mais claros
  cenario/ameia_fundo.png  32x24    a ameia de enfeite do terraco, escura: a clara e so a que segura o pato

Uso: python tools/arte/revisao_62_leitura.py [--salvar]
     sem argumento: so a previa em tools/arte/saida/revisao_62.png"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.paleta import hexc  # noqa: E402
from revisao_02_inimigos_partes.grade import salva_png, tira  # noqa: E402
from revisao_62_leitura_partes.ameia_de_fundo import ameia_de_fundo_tira  # noqa: E402
from revisao_62_leitura_partes.corvo_claro import corvo_claro_tira  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
TIRA_DO_CORVO = os.path.join(HERE, "saida", "revisao_62_corvo.png")
PREVIA = os.path.join(HERE, "saida", "revisao_62.png")
PAREDE_DA_TORRE = hexc("262b44")
AMPLIA = 5
POSES_DA_PREVIA = 8  # por linha: voo, mergulho e derrota


def previa(tamanho, ameia):
    largura, altura = tamanho
    folha = Image.new("RGBA", (largura * POSES_DA_PREVIA, altura * 3 + ameia.height + 4), PAREDE_DA_TORRE)
    corvos = Image.open(TIRA_DO_CORVO).convert("RGBA")
    for i in range(3 * POSES_DA_PREVIA):
        pose = corvos.crop((i * 2 * largura, 0, (i * 2 + 1) * largura, altura))
        folha.alpha_composite(pose, (i % POSES_DA_PREVIA * largura, i // POSES_DA_PREVIA * altura))
    folha.alpha_composite(ameia, (4, altura * 3 + 2))
    folha.alpha_composite(Image.open(os.path.join(ARTE, "cenario", "ameia.png")).convert("RGBA"), (48, altura * 3 + 2))
    folha.resize((folha.width * AMPLIA, folha.height * AMPLIA), Image.NEAREST).save(PREVIA)


def main():
    quadros, tamanho, pivo = corvo_claro_tira()
    print("corvo: quadro %dx%d, pivo %s (corvo.gd usa 26x27 e (13, 13))" % (*tamanho, pivo))
    ameia = ameia_de_fundo_tira()
    salva_png(tira(quadros), TIRA_DO_CORVO)
    previa(tamanho, ameia)
    if "--salvar" in sys.argv:
        salva_png(tira(quadros), os.path.join(ARTE, "corvo.png"))
        ameia.save(os.path.join(ARTE, "cenario", "ameia_fundo.png"))
        print("salvo: corvo.png e cenario/ameia_fundo.png")


if __name__ == "__main__":
    main()
