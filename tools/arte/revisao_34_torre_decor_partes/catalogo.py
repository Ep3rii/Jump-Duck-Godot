"""Lista das pecas do lote: nome do PNG -> (quadros, linhas, animada)."""
from revisao_34_torre_decor_partes.armadura import armadura
from revisao_34_torre_decor_partes.barris import barril, barris_pilha
from revisao_34_torre_decor_partes.caixotes import caixotes
from revisao_34_torre_decor_partes.cores import N
from revisao_34_torre_decor_partes.correntes import corrente_elo, correntes
from revisao_34_torre_decor_partes.escudo import escudo
from revisao_34_torre_decor_partes.estante import estante
from revisao_34_torre_decor_partes.janela import janela_grade
from revisao_34_torre_decor_partes.retrato import retrato_rei
from revisao_34_torre_decor_partes.tapecaria import tapecaria
from revisao_34_torre_decor_partes.teia import teia
from revisao_34_torre_decor_partes.velas import candelabro, velas_quadro


def pecas():
    """nome -> (lista de quadros G, linhas, animada)"""
    teia_q = [teia(f) for f in range(N)]
    return {
        "cenario/estante": ([estante(0), estante(1)], 1, False),
        "cenario/barril": ([barril(0), barril(1)], 1, False),
        "cenario/barris_pilha": ([barris_pilha()], 1, False),
        "cenario/armadura": ([armadura(f) for f in range(N)], 1, True),
        "cenario/correntes": ([correntes(f) for f in range(N)], 1, True),
        "cenario/corrente_elo": ([corrente_elo()], 1, False),
        "cenario/tapecaria": ([tapecaria(f) for f in range(N)], 1, True),
        "cenario/caixotes": ([caixotes(0), caixotes(1)], 1, False),
        "cenario/retrato_rei": ([retrato_rei()], 1, False),
        "cenario/janela_grade": ([janela_grade(f) for f in range(N)], 1, True),
        "cenario/teia": (teia_q + [q.espelha() for q in teia_q], 2, True),
        "cenario/velas": ([velas_quadro(f) for f in range(N)], 1, True),
        "cenario/candelabro": ([candelabro(f) for f in range(N)], 1, True),
        "cenario/escudo": ([escudo(0), escudo(1), escudo(2)], 1, False),
    }
