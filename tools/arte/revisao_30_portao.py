"""Revisao de arte, lote 30: o PORTAO DO TOPO (fim da fase 9 = fase8.tscn e comeco da fase 10 =
fase_final.tscn).
SUBSTITUIDO pelo lote 37 (revisao_37_porta_terraco.py); --salvar aqui volta o portao de ferro.

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255, luz de cima/esquerda):
  portao_topo.png  768x64  16 quadros de 48x64. Portao grande da torre: moldura de pedra com arco
                   (aduelas, pedra-chave com o rubi, ombreiras em blocos) e duas folhas de
                   madeira com cintas e rebites de ferro, o ESCUDO DE FERRO com o brasao dourado
                   do Rei Gaviao (o mesmo do estandarte, cenario/estandarte.png), a fechadura
                   grande embaixo dele e o FERROLHO (barra de ferro atravessando as folhas,
                   preso em duas argolas). O retangulo inteiro e pedra fora do arco (emenda com
                   a parede de cima). Contorno de 1 px 181425 (familia da pedra) em volta; a
                   madeira tem as linhas 3e2731 da familia dela.
                   Quadros (scripts/objetos/portao_topo.gd):
                     0-3   FECHADO com brilho: um reflexo corre pelo brasao, um brilho gira na
                           borda da fechadura e o rubi pulsa (laco de 4 enquanto espera a chave);
                     4-7   DESTRANCANDO: 4 a chave de prata na fechadura, 5 a chave gira (estalo),
                           6 o ferrolho corre 7 px para dentro da parede e 7 corre o resto, com o
                           brasao acendendo inteiro e a chave virando brilho;
                     8     fechado, destrancado (sem ferrolho): e onde a fase 10 para depois de
                           fechar atras do pato;
                     9-15  ABRINDO: as folhas giram para dentro (ficam estreitas, mais escuras e
                           um pouco mais baixas na ponta solta) e mostram o corredor escuro.
                   Origem no jogo: o meio da soleira (pixel (24, 64) do quadro = pe do portao no
                   chao); o quadro e desenhado em x - 24, y - 64.

Uso: python tools/arte/revisao_30_portao.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_30.png e GIF revisao_30_portao.gif
  --salvar: grava o PNG 1:1 (so se a paleta e os 16 quadros distintos passarem).
As partes ficam em tools/arte/revisao_30_portao_partes/ (medidas, cores, moldura, brasao, folhas,
corredor, quadros, conferencia, previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_30_portao_partes.conferencia import checa_paleta, distintos, tira  # noqa: E402
from revisao_30_portao_partes.medidas import N  # noqa: E402
from revisao_30_portao_partes.previa import previa  # noqa: E402
from revisao_30_portao_partes.quadros import quadro  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    quadros = [quadro(f) for f in range(N)]
    im = tira(quadros)
    n, idx = distintos(quadros)
    ok = checa_paleta(im) and n == N
    print("portao_topo  %dx%d  %d distintos %s%s" % (im.width, im.height, n, idx,
                                                    "" if ok else "  !! reprovada"))
    previa(quadros, ARTE, OUT)
    print("previa: tools/arte/saida/revisao_30.png (+ revisao_30_portao.gif)")
    if "--salvar" not in sys.argv:
        return
    if not ok:
        print("NAO gravei: corrija os avisos acima")
        return
    dest = os.path.join(ARTE, "portao_topo.png")
    im.save(dest)
    print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
