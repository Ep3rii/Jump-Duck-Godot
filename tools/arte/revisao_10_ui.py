"""Revisao de arte, lote 10: HUD, menu e controles de toque.
Tudo desenhado direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com as 32 cores da
Endesga 32, alfa 0 ou 255, luz de cima/esquerda e contorno de 1 px na cor da familia:
181425 (pedra/moldura de UI e logo) e 124e89 nas bolhas de folego (igual a bolhas.png).

Pecas (assets/sprites/arte/):
  ui/logo.png          16 quadros de 128x32: "JUMP DUCK" (JUMP branco, DUCK amarelo), cada letra
                       balancando 1 px com fase propria e um brilho diagonal passando; laco.
  ui/kit_ui.png        pecas de 9-slice lado a lado (fendas de 24 px; tamanho e margens de cada
                       uma em KIT, copiado em scripts/interface/ui/pincel_ui.gd KIT_PECAS): painel, botao, botao
                       selecionado, botao pequeno (normal e selecionado), placa de titulo, trilho
                       do volume (normal e selecionado), campo de tecla (normal e escolhido) e os
                       segmentos da barra de volume (vazio e cheio, 6x8, sem 9-slice).
                       Os botoes pequenos (11 a 13 px de altura) nao cabem margens de 8 px: as
                       margens de cada peca sao as menores que preservam cantos e sombra.
  fonte_grande.png     fonte grande 1:1 dos titulos (QUACK!, botao grande): letras de 10 px de
                       altura com contorno 181425 e sombra embaixo, ja coloridas: linha 0 branca,
                       linha 1 amarela, linha 2 marrom (texto de botao selecionado, sem contorno).
                       Celula de 12x18; a largura de cada letra vai para scripts/interface/pixel_font/glifos_fonte_grande.gd
                       (bloco "FONTE GRANDE", reescrito pelo --salvar).
  ui/bolha_ar.png      128x16, quadros de 8x8. Linha 0: bolha de folego balancando com reflexo
                       (16 desenhos, laco). Linha 1: estouro em 16 quadros, o ultimo e o anel
                       apagado (estado de bolha gasta).
  ui/botoes_toque.png  240x80. Linha de cima (48x48): direcional solto e os 4 bracos apertados
                       (cima, baixo, esquerda, direita; so o braco, para sobrepor ao solto).
                       Linha de baixo (32x32): A solto, A apertado, B solto, B apertado, pausa
                       solta, pausa apertada (a pausa e 16x16 no meio da celula).
Uso: python tools/arte/revisao_10_ui.py [--salvar]
  previa: tools/arte/saida/revisao_10.png (folha ampliada 4x) e GIFs revisao_10_*.gif
  --salvar: grava os PNG 1:1 (PIL direto) e atualiza o bloco da fonte grande em pixel_font/glifos_fonte_grande.gd
As partes ficam em tools/arte/revisao_10_ui_partes/ (cores, grade, imagens, fonte grande, logo,
kit, bolha, toque, previa); aqui so a entrada e a ordem de gravacao."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_10_ui_partes.bloco_gd import grava_meta  # noqa: E402
from revisao_10_ui_partes.bolha import bolhas  # noqa: E402
from revisao_10_ui_partes.fonte_grande import fonte_grande  # noqa: E402
from revisao_10_ui_partes.grade import distintos  # noqa: E402
from revisao_10_ui_partes.imagens import conferir, salva_gif, tira  # noqa: E402
from revisao_10_ui_partes.kit_ui import kit, kit_img  # noqa: E402
from revisao_10_ui_partes.logo import logo  # noqa: E402
from revisao_10_ui_partes.previa import previa  # noqa: E402
from revisao_10_ui_partes.toque import botoes_toque  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
PIXEL_FONT_GD = os.path.join(ROOT, "scripts", "interface", "pixel_font", "glifos_fonte_grande.gd")


def main():
    os.makedirs(OUT, exist_ok=True)
    lg = logo()
    kt = kit()
    kit_im, tabela = kit_img(kt)
    atlas, meta = fonte_grande()
    bol = bolhas()
    toq_im, d1, d2 = botoes_toque()
    logo_im = tira(lg)
    bolha_im = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    bolha_im.alpha_composite(tira(bol[0]), (0, 0))
    bolha_im.alpha_composite(tira(bol[1]), (0, 8))
    saidas = {"ui/logo.png": logo_im, "ui/kit_ui.png": kit_im, "fonte_grande.png": atlas,
              "ui/bolha_ar.png": bolha_im, "ui/botoes_toque.png": toq_im}
    for nome, im in saidas.items():
        conferir(nome, im)
    print("logo: %d desenhos distintos" % distintos(lg))
    print("bolha oscilar: %d, estouro: %d" % (distintos(bol[0]), distintos(bol[1])))
    print("kit (nome, x, y, w, h, margens):")
    for t in tabela:
        print("  ", t)
    previa(lg, kt, atlas, meta, (bol[0], bol[1]), (toq_im, d1, d2), OUT)
    salva_gif(OUT, "revisao_10_logo.gif", lg, "0099db", 70, 4)
    salva_gif(OUT, "revisao_10_bolha.gif", bol[0], "193c3e", 70, 12)
    salva_gif(OUT, "revisao_10_bolha_estouro.gif", bol[1], "193c3e", 45, 12)
    print("previa: tools/arte/saida/revisao_10.png e revisao_10_*.gif")
    if "--salvar" in sys.argv:
        os.makedirs(os.path.join(ARTE, "ui"), exist_ok=True)
        for nome, im in saidas.items():
            im.save(os.path.join(ARTE, nome))
            print("salvo:", nome)
        grava_meta(meta, PIXEL_FONT_GD)
        print("atualizado: scripts/interface/pixel_font/glifos_fonte_grande.gd (bloco FONTE GRANDE)")


if __name__ == "__main__":
    main()
