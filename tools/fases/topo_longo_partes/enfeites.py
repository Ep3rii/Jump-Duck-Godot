"""Enfeites do Topo da Torre: ameias nos terracos, tralha nos sotaos. Nada pendurado contra o ceu."""
import enfeites_torre as et
from gerar_partes.decor_torre import AMEIA, BARRIL, CAIXOTES, PILHA_BARRIS, VASO
from gerar_partes.tiles import px
from topo_longo_partes.medidas import ARENA, ARENA_LINHA, COLUNAS, F, REVOADA, VIVEIRO

SOTAOS = [(105, F - 3, 139, F + 2), (147, F - 6, 176, F + 2),
           (213, F - 5, 229, F - 1), (213, F - 1, 239, F + 3)]


def enfeita(f):
    for col0, linha0, col1, linha1 in SOTAOS:
        regiao = (px(col0), px(linha0), px(col1), px(linha1))
        et.pecas_de_chao(f, regiao, [CAIXOTES, BARRIL, VASO, PILHA_BARRIS], passo=80)
        et.teias(f, regiao, dist=120)
    dentro = (px(VIVEIRO[0] + 2), px(5), px(VIVEIRO[1] - 1), px(F + 1))
    et.pecas_de_chao(f, dentro, [VASO, CAIXOTES, BARRIL], passo=112)
    abertos = [(px(11), 0, px(100), px(F + 1)), (px(242), 0, px(VIVEIRO[0]), px(F + 1)),
               (px(REVOADA[0]), 0, px(ARENA[0]), px(F + 1)), (px(ARENA[0]), 0, px(COLUNAS), px(ARENA_LINHA + 1))]
    for regiao in abertos:
        et.pecas_de_chao(f, regiao, [AMEIA], passo=32, deslocar=0)
