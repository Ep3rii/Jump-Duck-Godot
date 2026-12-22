"""Enfeites do Vento Forte: so por dentro da torre (o lado de fora fica com o ceu)."""
import enfeites_torre as et
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, CANDELABRO, ESCUDO, ESTANTE, JANELA_QUEBRADA,
                                      PILHA_BARRIS, QUADROS, TAPECARIA, VASO, VELAS)
from gerar_partes.tiles import px
from vento_longo_partes.medidas import CEU, COLUNAS, LINHAS, PISO_DO_SALAO


def lado_de_fora():
    """(x0, y0, x1, y1) px dos andares a ceu aberto."""
    return (0, px(CEU[0]), px(COLUNAS), px(CEU[1]) + 1)


def enfeita(f):
    f.sem_enfeite.append(lado_de_fora())
    largura = px(COLUNAS)
    trechos = [(CEU[1], LINHAS, [CAIXOTES, ARMADURA, PILHA_BARRIS, ESTANTE, VASO], 120),
               (PISO_DO_SALAO + 1, CEU[0], [BARRIL, VELAS, CAIXOTES], 100),
               (0, PISO_DO_SALAO + 1, [ESTANTE, CANDELABRO, ARMADURA, VASO], 96)]
    for topo, fundo, pecas, passo in trechos:
        regiao = (0, px(topo) + 2, largura, px(fundo))
        et.pecas_de_chao(f, regiao, pecas, passo=passo)
        et.pecas_de_parede(f, regiao, [JANELA_QUEBRADA, TAPECARIA, QUADROS, ESCUDO], dist=112)
        et.teias(f, regiao, dist=200)
