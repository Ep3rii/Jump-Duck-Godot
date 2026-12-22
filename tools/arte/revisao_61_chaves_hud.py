"""Revisao de arte, lote 61: as chaves pequenas do HUD (pedido do dono de 2026-12-22: menores que as da fase).

  ui/chaves_hud.png   2 icones parados de 7x10: 0 a chave comum, de prata; 1 a chave dourada do Rei

Desenho proprio, 1:1 (encolher a chave de 16x16 borraria o pixel). Quem usa e
scripts/interface/ui/hud_chaves_ui.gd.
Uso: python tools/arte/revisao_61_chaves_hud.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import CONTORNO, contorna, folha, ponto, tira  # noqa: E402

DESTINO = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte", "ui", "chaves_hud.png")
LARGURA, ALTURA = 7, 10
# l luz, m meio, s sombra, o olho da argola
CHAVE = (".llm.", "lmoms", "lmoms", ".mms.", "..m..", "..mls", "..m..", "..mls")
PRATA = {"l": "c0cbdc", "m": "8b9bb4", "s": "5a6988", "o": CONTORNO}
OURO = {"l": "fee761", "m": "feae34", "s": "f77622", "o": "e43b44"}


def chave(cores):
    img = folha(LARGURA, ALTURA)
    for linha, coluna in product(range(len(CHAVE)), range(len(CHAVE[0]))):
        letra = CHAVE[linha][coluna]
        if letra in cores:
            ponto(img, coluna + 1, linha + 1, cores[letra])
    return contorna(img)


def main():
    icones = tira([chave(PRATA), chave(OURO)])
    icones.resize((icones.width * 16, icones.height * 16), 0).save(os.path.join(HERE, "saida", "revisao_61_chaves_hud.png"))
    if "--salvar" in sys.argv:
        icones.save(DESTINO)
        print("gravado", DESTINO)


if __name__ == "__main__":
    main()
