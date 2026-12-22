"""Enfeites do poco: nada que acenda alem das tochas, que a agua apaga (velas no fundo ficariam acesas)."""
import enfeites_torre as et
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, ESCUDO, ESTANTE, JANELA_QUEBRADA, PILHA_BARRIS,
                                     TAPECARIA, VASO)
from gerar_partes.tiles import px
from poco_longo_partes.medidas import COLUNAS, LINHAS, POCO, SALA_DO_PORTAO


def enfeita(f):
    alto = px(SALA_DO_PORTAO + 1)
    salas = [(0, alto, px(POCO[0]), px(LINHAS)), (px(POCO[1] + 1), alto, px(COLUNAS), px(LINHAS))]
    for regiao in salas:
        et.pecas_de_chao(f, regiao, [BARRIL, CAIXOTES, VASO, PILHA_BARRIS, ARMADURA], passo=88)
        et.pecas_de_parede(f, regiao, [ESCUDO, JANELA_QUEBRADA], dist=112)
        et.teias(f, regiao, dist=160)
    poco = (px(POCO[0]), alto, px(POCO[1] + 1), px(LINHAS))
    et.pecas_de_parede(f, poco, [ESCUDO, TAPECARIA, JANELA_QUEBRADA], dist=176)
    et.pecas_de_chao(f, (0, 0, px(COLUNAS), alto), [ESTANTE, ARMADURA, VASO], passo=96)
