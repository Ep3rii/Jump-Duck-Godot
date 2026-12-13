"""Revisao de arte, lote 38: MAPA DA AVENTURA, o fundo do menu principal (decisao do dono).

Pecas (gravadas com --salvar em assets/sprites/arte/ui/, 1 px do arquivo = 1 px do jogo):
  mapa_aventura.png  320x180  mapa desenhado a mao em pergaminho, a aventura toda da esquerda
                     para a direita e de baixo para cima: fazenda (celeiro e moinho), caminho
                     (estrada e campos), brejo (pocas e taboas), lago do jacare gigante e a torre
                     do Rei Gaviao (corredor, trono, escadaria, vento, poco e o terraco do topo ao
                     por do sol), ligados por uma trilha pontilhada. Sem texto (o jogo escreve com
                     a fonte dele). Livres: o canto do logo (x 8..136, y 6..38) e a faixa de baixo
                     (y 150..180) para legenda e botoes.
  mapa_marcos.png    64x16    4 marcos parados de 16x16: 0 liberada, 1 trancada (cadeado),
                     2 anel de selecao (miolo vazio, por cima de outro marco), 3 concluida (estrela).
  mapa_marcos.json   {"pontos": centro de cada fase na ordem de lista_fases.gd, "trilha": canto
                     de cima a esquerda de cada pontinho 2x2 da trilha, "lado_marco": 16}

Uso: python tools/arte/revisao_38_mapa_aventura.py [--salvar] [--forcar]
     previa ampliada (marcos de exemplo por cima) em tools/arte/saida/revisao_38.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_38_mapa_aventura_partes.marcos import tira_dos_marcos  # noqa: E402
from revisao_38_mapa_aventura_partes.montagem import monta_mapa  # noqa: E402
from revisao_38_mapa_aventura_partes.saida import grava_json_dos_pontos, grava_png_da_arte, previa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PASTA_UI = os.path.join(ROOT, "assets", "sprites", "arte", "ui")
PREVIA = os.path.join(HERE, "saida", "revisao_38.png")


def main():
    mapa, pontinhos = monta_mapa()
    tira = tira_dos_marcos()
    previa(mapa, tira, PREVIA)
    print("previa em", PREVIA)
    if "--salvar" not in sys.argv:
        return
    for nome, canvas in (("mapa_aventura.png", mapa), ("mapa_marcos.png", tira)):
        if grava_png_da_arte(canvas, os.path.join(PASTA_UI, nome)):
            print("salvo em assets/sprites/arte/ui/%s" % nome)
    grava_json_dos_pontos(os.path.join(PASTA_UI, "mapa_marcos.json"), pontinhos)
    print("salvo em assets/sprites/arte/ui/mapa_marcos.json (%d pontinhos na trilha)" % len(pontinhos))


if __name__ == "__main__":
    main()
