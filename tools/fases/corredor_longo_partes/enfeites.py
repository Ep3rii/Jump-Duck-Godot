"""Enfeites do Corredor do Rei longo: brejo do lado de fora, estandartes, estantes e pecas da torre."""
import enfeites_torre as et
from corredor_longo_partes.medidas import (ANTECAMARA, BIBLIOTECA, F, FACHADA, LUSTRES, TETO_ANTECAMARA,
                                           TETO_CORREDOR, TETO_LUSTRES, Y)
from fases_torre_partes.comum import estandartes
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, ESCUDO, ESTANTE, QUADROS, RETRATO,
                                      TAPECARIA, VASO)
from gerar_partes.tiles import px


def brejo_e_arco(f):
    """Decoracao.gd: 6 junco, 17 arvore morta, 19 taboa, 20 cogumelos, 21 toco, 23 nevoa."""
    for x, tipo in [(24, 19), (104, 6), (150, 17), (126, 20), (200, 19), (236, 6), (268, 21)]:
        f.add("decoracao", x, Y, tipo=tipo)
    f.add("decoracao", 0, Y - 10, tipo=23, tiles_w=11)
    f.add("decoracao", 112, Y - 22, tipo=23, tiles_w=10)
    f.tocha(px(FACHADA[0] + 2), Y - 28)


def _estandartes(f):
    estandartes(f, [26, 44, 58, 88], y=px(TETO_CORREDOR + 1) + 16)
    estandartes(f, [104, 142, 186], y=48)
    estandartes(f, [292, 312, 344, 362, 390], y=px(TETO_ANTECAMARA + 1) + 16)


def enfeita(f):
    _estandartes(f)
    fora = px(FACHADA[1] + 2)
    regioes = {"corredor": (fora, 0, px(BIBLIOTECA[0]), f.mapa.rows * 16),
               "biblioteca": (px(BIBLIOTECA[0]), 0, px(BIBLIOTECA[1] + 1), f.mapa.rows * 16),
               "lustres": (px(LUSTRES[0]), 0, px(LUSTRES[1] + 1), f.mapa.rows * 16),
               "antecamara": (px(ANTECAMARA[0]), 0, f.mapa.cols * 16, f.mapa.rows * 16)}
    et.pecas_de_chao(f, regioes["corredor"], [ARMADURA, VASO, BARRIL], passo=152, largura_min=6)
    et.pecas_de_chao(f, regioes["biblioteca"], [ESTANTE, ESTANTE, VASO, ESTANTE], passo=72, largura_min=4)
    et.pecas_de_chao(f, regioes["antecamara"], [ARMADURA, VASO, CAIXOTES, ARMADURA], passo=136, largura_min=6)
    for nome in ("corredor", "biblioteca", "antecamara"):
        et.pecas_de_parede(f, regioes[nome], [QUADROS, TAPECARIA, ESCUDO, RETRATO], dist=136)
    et.teias(f, regioes["lustres"], dist=240)
    et.teias(f, regioes["biblioteca"], dist=320)
