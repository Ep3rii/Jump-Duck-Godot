"""Revisao de arte, lote 43: um HORIZONTE pintado por fase ao ar livre, cada um com o seu marco.

O fundo fica parado na tela (sem parallax). Cada peca tem 480x190 px (1 px do arquivo = 1 px do
jogo), com a base na base da tela, e substitui as montanhas e as colinas de longe.
Pecas (gravadas com --salvar em assets/sprites/arte/fundo/):
  horizonte_fazenda.png  colinas lavradas, moinho, celeiro e silo, serra baixa e azulada
  horizonte_caminho.png  macico nevado, vale com rio serpenteando e ponte de pedra em arco
  horizonte_brejo.png    casa de palafita torta, ponte de tabuas e arvores de copa caida
  horizonte_pantano.png  arvore gigante oca e morta, aqueduto quebrado e penhascos
  horizonte_topo.png     mar de nuvens visto de cima, picos e torres distantes
As cores sao de luz neutra: o jogo multiplica pela tinta da hora (horas_ceu.gd).

Uso: python tools/arte/revisao_43_horizontes.py [--salvar] [--forcar]
     simulacoes da tela de cada fase em tools/arte/saida/revisao_43_<fase>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_38_mapa_aventura_partes.saida import grava_png_da_arte  # noqa: E402
from revisao_43_horizontes_partes.brejo import horizonte_do_brejo  # noqa: E402
from revisao_43_horizontes_partes.caminho import horizonte_do_caminho  # noqa: E402
from revisao_43_horizontes_partes.fazenda import horizonte_da_fazenda  # noqa: E402
from revisao_43_horizontes_partes.pantano import horizonte_do_pantano  # noqa: E402
from revisao_43_horizontes_partes.simulacao import grava_simulacao  # noqa: E402
from revisao_43_horizontes_partes.topo import horizonte_do_topo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
PASTA_FUNDO = os.path.join(ROOT, "assets", "sprites", "arte", "fundo")
SAIDA = os.path.join(HERE, "saida")
PINTORES = {"fazenda": horizonte_da_fazenda, "caminho": horizonte_do_caminho,
            "brejo": horizonte_do_brejo, "pantano": horizonte_do_pantano, "topo": horizonte_do_topo}


def main():
    os.makedirs(SAIDA, exist_ok=True)
    for fase, pinta in PINTORES.items():
        horizonte = pinta()
        simulacao = os.path.join(SAIDA, "revisao_43_%s.png" % fase)
        grava_simulacao(fase, horizonte, PASTA_FUNDO, simulacao)
        print("simulacao em", simulacao)
        nome = "horizonte_%s.png" % fase
        if "--salvar" in sys.argv and grava_png_da_arte(horizonte, os.path.join(PASTA_FUNDO, nome)):
            print("salvo em assets/sprites/arte/fundo/%s" % nome)


if __name__ == "__main__":
    main()
