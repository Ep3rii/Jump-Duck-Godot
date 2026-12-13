"""Revisao de arte, lote 11: fundos e tiles (sol, tocha, bandeira, passaros, vista da janela e
escadas do tileset de grama).

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  fundo/sol.png          768x48   16 quadros de 48x48. Disco e paleta iguais ao anterior; 8 raios
                                  longos (fee761) e 8 curtos (feae34) que GIRAM 45 graus no laco
                                  (simetria de 8: o quadro 15 emenda no 0) e pulsam o comprimento.
                                  Origem: centro (24,24).
  fundo/tocha.png        256x32   16 quadros de 16x32. Cabo e aro iguais; chama com 16 desenhos
                                  unicos: lingua que sobe, ponta que balanca, bojos que andam para
                                  cima e uma fagulha subindo. Origem: base do suporte (como antes).
  fundo/bandeira.png     320x44   16 quadros de 20x44. Estandarte da parede com o brasao do
                                  cenario/estandarte.png um tom mais escuro (camada de fundo),
                                  ondulando suave: a barra fica parada e o pano balanca mais
                                  embaixo, com as dobras andando. Contorno 3e2731.
                                  Origem: topo-centro (x - 10).
  fundo/passaro.png      128x8    16 quadros de 8x8. Passarinho distante com batida de asas em
                                  16 fases (descida com a asa esticada, subida com o punho
                                  dobrado, corpo subindo e descendo). 3a4466 (corpo e asa de
                                  perto) e 181425 (asa de longe e olho), sem contorno separado.
                                  Origem: centro (4,4).
  fundo/janela_vista.png 120x46   5 quadros de 24x46, um por andar (0 a 4): o lado de fora visto
                                  pela janela da torre, com as formas das camadas de fundo
                                  (montanhas, colinas, nuvens, mar de nuvens). O ceu e
                                  transparente (o parallax.gd pinta o ceu da hora atras). A faixa
                                  JANELA_FAIXA de cada andar emenda na horizontal (periodo 24): o
                                  codigo rola essa faixa 1 px a cada ~400 ms. Origem: topo-esquerda
                                  da abertura da janela.
  tileset_grama.png      64x160   so muda: contorno do topo da grama 265c42 -> 193c3e (familia
                                  vegetacao) nas linhas 0-8, e a linha 9 (blocos 36/37, escadas)
                                  refeita: quina e topo dos degraus 193c3e, 265c42 como sombra
                                  interna no canto do degrau e 2 px de franja serrilhada
                                  3e8948/733e39 embaixo de cada degrau (igual ao bloco 16). A
                                  colisao nao muda (o desenho segue os mesmos degraus de 4 px).

Uso: python tools/arte/revisao_11_fundos.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_11.png e GIFs revisao_11_*.gif
  --salvar: grava os PNGs acima 1:1 com PIL (o tileset e lido do proprio PNG e reprocessado:
            rodar de novo da o mesmo resultado).
As pecas ficam em tools/arte/revisao_11_fundos_partes/ (grade, cores, sol, tocha, bandeira,
passaro, vista, tileset, conferencia, previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_11_fundos_partes.catalogo import ANIM, QUADRO, pecas  # noqa: E402
from revisao_11_fundos_partes.conferencia import (checa_paleta, deslocados,  # noqa: E402
                                                  distintos, quadros_de)
from revisao_11_fundos_partes.cores import N  # noqa: E402
from revisao_11_fundos_partes.previa import previa  # noqa: E402
from revisao_11_fundos_partes.vista import confere_faixas, vista  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
FUNDO = os.path.join(ARTE, "fundo")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def _confere_pecas(p):
    ok = True
    for nome, im in p.items():
        ok &= checa_paleta(nome, im)
        if nome not in ANIM:
            print("%-20s %dx%d" % (nome, im.width, im.height))
            continue
        q = quadros_de(im, QUADRO[nome])
        n, idx = distintos(q)
        des = deslocados(q)
        print("%-20s %dx%d  %d distintos %s%s" % (nome, im.width, im.height, n, idx,
                                                 ("  deslocados: %s" % des) if des else ""))
        ok &= n == N and not des
    return ok


def main():
    p = pecas(ARTE)
    ok = _confere_pecas(p)
    for m in confere_faixas([vista(a) for a in range(5)]):
        print("  !!", m)
    previa(p, OUT, os.path.join(FUNDO, "janela.png"))
    print("previa: tools/arte/saida/revisao_11.png (+ revisao_11_*.gif)")
    if "--salvar" not in sys.argv:
        return
    if not ok:
        print("NAO gravei: corrija os avisos acima")
        return
    for nome, im in p.items():
        dest = os.path.join(ARTE, nome + ".png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
