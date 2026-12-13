"""Revisao de arte, lote 19 (BREJO): tileset do brejo e tileset de transicao (grama umida).

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255), com o MESMO arranjo de
blocos do tileset_grama.png (4 colunas x 10 linhas de 16x16, os mesmos indices que o auto-tile
de scripts/nucleo/level/auto_tile_grama.gd retile escolhe e o mesmo custom data solid/rampa do .tres):
  tileset_brejo.png        lama encharcada escura (733e39 com grumos 3e2731) e musgo ralo no
                           topo (3e8948/265c42, contorno 193c3e): so a primeira linha de musgo e
                           continua, embaixo dela ficam fiapos de musgo pendurados em ~40% das
                           colunas (o resto e lama). Sem flores. Variacoes:
                             16 topo liso (o que a agua.gd poe no fundo dos lagos)
                             17 topo com uma poca (3a4466/5a6988 com brilho 8b9bb4)
                             18 topo com pedra molhada
                             19 topo com cogumelo do brejo (c28569/ead4aa)
                             20 lama com pedras molhadas, 21 lama com raiz, 22 lama com tufo de
                             musgo enterrado, 23 lama com raiz bifurcada (21-23 mantem as
                             rachaduras escuras do tileset de grama).
                           Linha 8 (tronco e ponte das plataformas feitas a mao) fica com a
                           madeira escurecida e musgo; linha 9 (rampas) segue a mesma regra do topo.
  tileset_grama_umida.png  transicao fazenda -> brejo (fase 2): a grama continua (linha clara
                           63c74d so na primeira linha de grama, o resto um tom mais escuro), sem
                           margaridas (as flores viram grama), terra b86f50 com manchas de umidade
                           733e39 e as mesmas variacoes 17 (poca) e 19 (cogumelo) do brejo.
O bloco 0 (quadriculado de referencia) fica igual ao do tileset de grama.

Os dois sao gerados a partir do assets/sprites/arte/tileset_grama.png (formas iguais: as
silhuetas, quinas e o contorno de baixo 3e2731 nao mudam; so as cores e os detalhes de dentro).
Recursos do Godot: assets/tilesets/brejo_solida.tres e assets/tilesets/grama_umida_solida.tres
(copias do grama_solida.tres com a outra textura; mesmo custom data).

Uso: python tools/arte/revisao_19_brejo_tiles.py [--salvar]
  sem argumento: previas ampliadas em tools/arte/saida/revisao_19_*.png
  --salvar: grava os dois PNGs 1:1 (e as previas).
As partes ficam em tools/arte/revisao_19_brejo_tiles_partes/ (cores, blocos, recolore, pintura,
tilesets, conferencia, previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_19_brejo_tiles_partes.conferencia import confere  # noqa: E402
from revisao_19_brejo_tiles_partes.previa import grava_previas  # noqa: E402
from revisao_19_brejo_tiles_partes.tilesets import brejo, umida  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)
FONTE = os.path.join(ARTE, "tileset_grama.png")


def main():
    src = Image.open(FONTE).convert("RGBA")
    b = brejo(src)
    u = umida(src)
    confere(b, "tileset_brejo", src)
    confere(u, "tileset_grama_umida", src)
    grava_previas(src, u, b, OUT)
    if "--salvar" in sys.argv:
        b.save(os.path.join(ARTE, "tileset_brejo.png"))
        u.save(os.path.join(ARTE, "tileset_grama_umida.png"))
        print("gravados tileset_brejo.png e tileset_grama_umida.png")


if __name__ == "__main__":
    main()
