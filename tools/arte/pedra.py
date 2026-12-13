"""Tileset de pedra da torre (16x16, Endesga 32), com os MESMOS 36 blocos e indices do tileset de
grama (4x9 blocos): assim o auto-tile do jogo (AutoTileGrama.retile) serve para os dois. A folha
que esta no jogo fica em texto (pedra_partes/folha_do_jogo.py) e recebe as correcoes da revisao
de 26/11/2026. Os geradores antigos da torre (pedras de tamanhos diferentes, que na reducao
16x16 ganhavam riscos azuis) sairam: nada mais os chamava.
Uso: python tools/arte/pedra.py [--salvar]   (previa em tools/arte/saida/pedra_cena.png)
As partes ficam em tools/arte/pedra_partes/ (folha do jogo, correcoes, folha final, cena de
previa, catalogo); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pedra_partes.catalogo import pecas  # noqa: E402,F401  (previa16.py chama pedra.pecas())
from pedra_partes.cena import atlas, cena  # noqa: E402
from pedra_partes.folha import blocos16, folha_para_salvar  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    blocos = blocos16()
    cena(blocos, ARTE, OUT)
    atlas(blocos, 3).save(os.path.join(OUT, "pedra_blocos.png"))
    if "--salvar" in sys.argv:
        folha_para_salvar().save(os.path.join(ARTE, "tileset_pedra.png"))
        print("salvo: assets/sprites/arte/tileset_pedra.png")
    print("ok")


if __name__ == "__main__":
    main()
