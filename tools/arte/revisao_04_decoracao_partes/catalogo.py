"""Todas as pecas do lote 4 por nome (listas de quadros, grades RGBA)."""
from revisao_04_decoracao_partes.contornos import celeiro, moinho_corpo, moinho_pas
from revisao_04_decoracao_partes.copa import arbusto, arvore_copa
from revisao_04_decoracao_partes.espantalho import espantalho
from revisao_04_decoracao_partes.plantacoes import plantacao_cenoura, plantacao_milho, plantacao_repolho
from revisao_04_decoracao_partes.portais_revistos import portal_escadaria, portal_topo
from revisao_04_decoracao_partes.trono import trono


def pecas():
    return {
        "plantacao_milho": plantacao_milho(),
        "plantacao_repolho": plantacao_repolho(),
        "plantacao_cenoura": plantacao_cenoura(),
        "espantalho": espantalho(),
        "arvore_copa": arvore_copa(),
        "arbusto": arbusto(),
        "moinho_corpo": moinho_corpo(),
        "moinho_pas": moinho_pas(),
        "celeiro": celeiro(),
        "trono": trono(),
        "portal_escadaria": portal_escadaria(),
        "portal_topo": portal_topo(),
    }
