"""Tileset de grama 16x16 (Endesga 32): a folha APROVADA bloco a bloco pelo dono (64x144, 4x9
blocos, 1 px = 1 px do jogo), guardada em texto, com as correcoes da revisao de 26/11/2026.
Os geradores antigos dos blocos novos (linhas 4-8, a partir do original do GameMaker
spr_tileSetGrama01.png) sairam: o original saiu do projeto e eles nao rodavam mais.
Uso: python tools/arte/tileset_novos.py [--salvar --antigo]
  sem argumento: previa em tools/arte/saida/tileset_grama16.png
  --salvar --antigo: grava assets/sprites/arte/tileset_grama.png (substituido por
  revisao_11_fundos.py; --salvar sozinho so avisa).
As partes ficam em tools/arte/tileset_novos_partes/ (folha aprovada, correcoes, folha final);
aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tileset_novos_partes.folha import folha_para_salvar  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_11_fundos.py; use --antigo para forcar")
        sys.exit(0)
    if "--salvar" in sys.argv:
        folha_para_salvar().save(os.path.join(ARTE, "tileset_grama.png"))
        print("salvo em assets/sprites/arte/tileset_grama.png")
        return
    big = folha_para_salvar()
    big.save(os.path.join(OUT, "tileset_grama16.png"))
    print("previa em tools/arte/saida/tileset_grama16.png")


if __name__ == "__main__":
    main()
