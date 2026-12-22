"""Enfeites da Escadaria longa: cada trecho com a sua cara (salao, oficina, relojoaria, campanario)."""
import enfeites_torre as et
from escadaria_longa_partes.andar import ANTIGA, andar_da_escadaria
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, CANDELABRO, ESCUDO, ESTANTE, JANELA_GRADE,
                                      MESA_MAPA, PILHA_BARRIS, QUADROS, RETRATO, TAPECARIA, VASO, VELAS)
from gerar_partes.tiles import meio, px


def _pe_da_torre(f, largura):
    def y(antiga):
        return px(antiga + ANTIGA)
    et.pecas_de_chao(f, (0, y(57), largura, y(81)),
                     [ESTANTE, ARMADURA, PILHA_BARRIS, VELAS, MESA_MAPA, VASO, BARRIL])
    et.pecas_de_chao(f, (px(12), y(18), px(28), y(57)), [ARMADURA, BARRIL, CAIXOTES, ESTANTE], passo=72)
    et.pecas_de_chao(f, (0, y(18), largura, y(57)), [BARRIL, VELAS], passo=200)
    et.correntes(f, [(meio(13), y(57)), (meio(25), y(57)), (meio(13), y(47)), (meio(26), y(47)),
                     (meio(14), y(27)), (meio(24), y(27))])


def enfeita(f):
    largura, altura = f.mapa.cols * 16, f.mapa.rows * 16
    _pe_da_torre(f, largura)
    trechos = [(0, 6, [CAIXOTES, PILHA_BARRIS, BARRIL]), (6, 12, [MESA_MAPA, ESTANTE, VELAS]),
               (12, 18, [VASO, CANDELABRO, BARRIL]), (18, 19, [ARMADURA, CANDELABRO, VASO])]
    for primeiro, fim, pecas in trechos:
        topo = max(0, andar_da_escadaria(fim - 1).y(8))
        et.pecas_de_chao(f, (0, topo, largura, andar_da_escadaria(primeiro).y() + 1), pecas, passo=120)
    et.pecas_de_parede(f, (0, 0, largura, altura), [TAPECARIA, QUADROS, ESCUDO, JANELA_GRADE, RETRATO])
    et.teias(f, (0, 0, largura, altura), dist=200)
