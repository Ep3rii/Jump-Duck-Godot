"""Enfeites da Sala do Trono longa: cadeiras e candelabros do banquete, barris da adega, a fonte e a
galeria de retratos. A arena do duelo fica livre (as grades e o trono ja enchem a tela)."""
import enfeites_torre as et
from gerar_partes.decor_torre import (ARMADURA, CADEIRA, CANDELABRO, ESCUDO, FONTE, PILHA_BARRIS, QUADROS,
                                      RETRATO, TAPECARIA, VASO)
from gerar_partes.tiles import meio, px
from trono_longo_partes.medidas import ADEGA, ADEGA_BAIXO, ANTESSALA, ARENA, BANQUETE, F, Y
from trono_longo_partes.terreno import PEDESTAL

CADEIRAS = [(19, 1), (32, 0), (50, 1), (59, 0)]  # (coluna, desenho): uma em cada ponta das mesas


def _banquete(f):
    for col, desenho in CADEIRAS:
        f.add("decoracao", meio(col), Y, tipo=CADEIRA, variacao=desenho)
    f.add("decoracao", meio(8), Y, tipo=CANDELABRO)


def _adega(f):
    for col in (110, 128, 152):
        linha = ADEGA_BAIXO if col < 136 else ADEGA_BAIXO - 4
        f.add("decoracao", meio(col), px(linha), tipo=PILHA_BARRIS)


def enfeita(f):
    _banquete(f)
    _adega(f)
    f.add("decoracao", px(PEDESTAL[0] + 3), px(F - 6), tipo=FONTE)
    f.add("decoracao", meio(ARENA[0] + 19), Y, tipo=13)  # o trono
    H = f.mapa.rows * 16
    regioes = [(0, 0, px(BANQUETE[1] + 1), H), (px(ADEGA[0]), 0, px(ADEGA[1] + 1), H),
               (px(ANTESSALA[0]), 0, px(ANTESSALA[1] + 1), H), (px(ARENA[1] + 1), 0, f.mapa.cols * 16, H)]
    for regiao in regioes:
        et.pecas_de_chao(f, regiao, [ARMADURA, VASO, CANDELABRO, VASO], passo=136, largura_min=5)
        et.pecas_de_parede(f, regiao, [RETRATO, TAPECARIA, QUADROS, ESCUDO], dist=128)
    et.teias(f, regioes[1], dist=200)
