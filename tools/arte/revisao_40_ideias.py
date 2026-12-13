"""Revisao de arte, lote 40: ideias novas (bichos que dao dicas, dois inimigos, pena secreta e o
chapeu de premio). Ainda sem uso no jogo: so a arte.

Pecas (gravadas com --salvar em assets/sprites/arte/, tiras horizontais 1:1, contorno 3e2731):
  sapo.png, sapo_fala.png      256x16 cada  quadro 16x16  parado / fala  pivo (8, 15) (pe no chao)
  coruja.png, coruja_fala.png  256x16 cada  quadro 16x16  parado / fala  pivo (8, 15) (garras no chao)
  cobra.png        1104x17   quadro 23x17  rasteja 0-15, bote 16-31, derrota 32-47
                                           pivo (12, 16), o mesmo da raposa
  corvo.png        1248x27   quadro 26x27  voo 0-15, mergulho 16-31, derrota 32-47
                                           pivo (13, 13), meio do corpo (como o gaviaozinho)
  pena_dourada.png  256x16   quadro 16x16  giro 0-15                       pivo (8, 8), o meio
  chapeu_pato.png    10x6    quadro unico                                  apoio (5, 5), o pixel
                                           de baixo do meio (ver revisao_40_ideias_partes/chapeu.py)
Tudo olha para a DIREITA (o jogo espelha). Cada bloco tem 16 desenhos distintos.

Uso: python tools/arte/revisao_40_ideias.py [--salvar]
  sem argumento: previa em tools/arte/saida/revisao_40.png e GIFs revisao_40_<peca>_<bloco>.gif
  --salvar: grava os PNGs so se todas as conferencias passarem (16 distintos por bloco, Endesga 32,
            alfa 0/255 e o verifica_arte com a entrada de catalogo de cada peca)
As partes ficam em tools/arte/revisao_40_ideias_partes/ (um modulo por bicho, formas, catalogo,
conferencia, previa); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_02_inimigos_partes.grade import salva_png, tira  # noqa: E402
from revisao_40_ideias_partes.catalogo import BLOCOS, pecas  # noqa: E402
from revisao_40_ideias_partes.conferencia import confere_tudo  # noqa: E402
from revisao_40_ideias_partes.previa import grava_folha, grava_gifs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    quadros, specs = pecas()
    ok = confere_tudo(quadros, specs, BLOCOS, os.path.join(OUT, "revisao_40_tiras"))
    grava_folha(quadros, BLOCOS, os.path.join(OUT, "revisao_40.png"))
    grava_gifs(quadros, BLOCOS, OUT, "revisao_40")
    for nome, (w, h, _, _, n) in specs.items():
        print("  %-12s %dx%d, quadro %dx%d, %d quadros" % (nome, w * n, h, w, h, n))
    if "--salvar" in sys.argv and ok:
        for nome, qs in quadros.items():
            salva_png(tira(qs), os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/: " + ", ".join(n + ".png" for n in quadros))
    print("ok" if ok else "ATENCAO: alguma conferencia falhou (nada gravado)")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
