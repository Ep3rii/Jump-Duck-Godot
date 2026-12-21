"""Enfeites da Sala do Trono: cadeiras e candelabros do banquete, barris da adega, a fonte e a galeria de
retratos. A arena do duelo fica livre (as grades e o trono ja enchem a tela)."""
import enfeites_torre as et
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CADEIRA, CAIXOTES, CANDELABRO, ESCUDO, FONTE,
                                      PILHA_BARRIS, QUADROS, RETRATO, TAPECARIA, VASO)
from gerar_partes.tiles import meio, px
from trono_longo_partes.banquete import CADEIRAS
from trono_longo_partes.claustro import PEDESTAL
from trono_longo_partes.medidas import ADEGA, ANTESSALA, ARENA, BANQUETE, ENTRADA, NOBRE, Y

TRONO = 13


def enfeita(f):
    for coluna, desenho in CADEIRAS:
        f.add("decoracao", meio(coluna), px(ENTRADA), tipo=CADEIRA, variacao=desenho)
    f.add("decoracao", px(PEDESTAL[0] + 3), px(NOBRE - 6), tipo=FONTE)
    f.add("decoracao", meio(ARENA[0] + 19), Y, tipo=TRONO)
    altura = f.mapa.rows * 16
    regioes = {nome: (px(c0), 0, px(c1 + 1), altura)
               for nome, (c0, c1) in (("banquete", BANQUETE), ("adega", ADEGA), ("sala", ANTESSALA),
                                      ("fim", (ARENA[1] + 1, f.mapa.cols - 1)))}
    et.pecas_de_chao(f, regioes["adega"], [PILHA_BARRIS, BARRIL, CAIXOTES], passo=112, largura_min=5)
    for nome in ("banquete", "sala", "fim"):
        et.pecas_de_chao(f, regioes[nome], [ARMADURA, VASO, CANDELABRO, VASO], passo=136, largura_min=5)
    for regiao in regioes.values():
        et.pecas_de_parede(f, regiao, [RETRATO, TAPECARIA, QUADROS, ESCUDO], dist=128)
    et.teias(f, regioes["adega"], dist=200)
