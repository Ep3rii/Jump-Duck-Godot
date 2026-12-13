"""Tira do gaviao chefe do lote 5: 192 quadros de 48x48 por linha (12 blocos de 16), 5 linhas
de dano (G_NIVEIS)."""
import math

from chefes_partes.gaviao_cores import G_NIVEIS
from chefes_partes.gaviao_estados import gaviao_atordoado, gaviao_investida
from revisao_05_chefes_partes.gaviao_ajustes import contorno_ave
from revisao_05_chefes_partes.gaviao_derrota import g_derrota
from revisao_05_chefes_partes.gaviao_furia_fuga import CLARAO, F2, g_fuga, g_furia
from revisao_05_chefes_partes.gaviao_raspar import g_raspar
from revisao_05_chefes_partes.gaviao_voo import g_fala, g_grito, g_mergulho, g_voo
from revisao_05_chefes_partes.grade import troca_paleta

G_BLOCOS = ("voo", "grito", "mergulho", "investida", "atordoado", "raspar", "furia", "fuga",
            "fala", "derrota", "grito_clarao", "voo_furia")


def _atordoado(i, nivel):
    return gaviao_atordoado(i * 2 * math.pi / 16.0, nivel, i)


# os blocos desenhados (na ordem em que cada quadro i e desenhado); clarao e voo_furia sao trocas
# de paleta do grito e do voo
DESENHADOS = (("voo", g_voo), ("grito", g_grito), ("mergulho", g_mergulho), ("investida", gaviao_investida),
              ("atordoado", _atordoado), ("raspar", g_raspar), ("furia", g_furia), ("fuga", g_fuga),
              ("fala", g_fala), ("derrota", g_derrota))


def _quadro(base, b, i):
    if b == "grito_clarao":
        return troca_paleta(base[("grito", i)], CLARAO)
    if b == "voo_furia":
        return troca_paleta(base[("voo", i)], F2)
    return base[(b, i)]


def _linha(nivel):
    base = {}
    for i in range(16):
        for nome, desenha in DESENHADOS:
            base[(nome, i)] = desenha(i, nivel)
    return [contorno_ave(_quadro(base, b, i)) for b in G_BLOCOS for i in range(16)]


def tira_gaviao():
    return [_linha(nivel) for nivel in range(G_NIVEIS)]
