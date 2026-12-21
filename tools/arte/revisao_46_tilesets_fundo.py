"""Revisao de arte, lote 46: atlas de 16x16 dos TILESETS do fundo (pedido 2026-12-21: sem parallax, o
cenario de fundo e feito de tiles parados no nivel).

Nao desenha arte nova a nao ser o teto de nuvens da chuva: encaixa as pecas de assets/sprites/arte/fundo/
em grades de 16 px e grava em assets/sprites/arte/fundo/tiles/:
  ceu.png            uma linha por hora: 5 faixas lisas, 4 passagens em quadriculado e 3 com estrelas
  nuvens.png         grande, media, pequena e o teto de chuva (emenda dos lados)
  sol.png, lua.png   o sol com os 16 quadros
  horizonte_*.png, marco_*.png, montanhas.png, colinas_*.png, brejo_*.png, nevoa.png, torre_*.png
  parede_*.png, coluna.png, bandeira.png (16 quadros), janelas.png, friso.png, celeiro.png

Uso: python tools/arte/revisao_46_tilesets_fundo.py [--salvar]
Depois: godot --headless --path . --import  e  godot --headless --path . -s tools/arte/cria_tilesets_fundo.gd
(grava os TileSets em assets/tilesets/fundo/)."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_46_tilesets_fundo_partes.atlas import encaixa, tira_animada  # noqa: E402
from revisao_46_tilesets_fundo_partes.ceu import tiles_das_nuvens, tiles_do_ceu  # noqa: E402
from revisao_46_tilesets_fundo_partes.torre import tile_do_friso, tiles_das_janelas  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
FUNDO = os.path.join(ARTE, "fundo")
SAIDA = os.path.join(FUNDO, "tiles")
FASES = ("fazenda", "caminho", "brejo", "pantano", "topo")
ANDARES = ("corredor", "trono", "escadaria", "vento", "poco")
INTEIRAS = (["horizonte_%s" % f for f in FASES] + ["marco_%s" % f for f in FASES] + ["parede_%s" % a for a in ANDARES]
            + ["torre_muito_longe", "torre_longe", "torre_media", "torre_perto", "montanhas", "colinas_longe",
               "colinas_perto", "colinas_perto_estrada", "brejo_perto", "nevoa", "coluna", "lua"])
CELEIRO_ENTERRA = 4  # px do pe do celeiro escondidos atras do chao


def abre(nome):
    return Image.open(os.path.join(FUNDO, nome + ".png")).convert("RGBA")


def atlas():
    pecas = {nome: encaixa(abre(nome)) for nome in INTEIRAS}
    pecas["ceu"] = tiles_do_ceu()
    pecas["nuvens"] = tiles_das_nuvens(abre)
    pecas["sol"] = tira_animada(abre("sol"), 16)
    pecas["bandeira"] = tira_animada(abre("bandeira"), 16)
    pecas["janelas"] = tiles_das_janelas(abre)
    pecas["friso"] = tile_do_friso()
    celeiro = Image.open(os.path.join(ARTE, "cenario", "celeiro_fundo.png")).convert("RGBA")
    pecas["celeiro"] = encaixa(celeiro, 16 - CELEIRO_ENTERRA)
    return pecas


def main():
    pecas = atlas()
    for nome, peca in sorted(pecas.items()):
        assert peca.width % 16 == 0 and peca.height % 16 == 0, nome
        print("%-24s %3dx%-3d tiles" % (nome, peca.width // 16, peca.height // 16))
    if "--salvar" not in sys.argv:
        return
    os.makedirs(SAIDA, exist_ok=True)
    for nome, peca in pecas.items():
        peca.save(os.path.join(SAIDA, nome + ".png"))
    print("salvos %d atlas em assets/sprites/arte/fundo/tiles/" % len(pecas))


if __name__ == "__main__":
    main()
