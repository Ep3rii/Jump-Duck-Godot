"""Todas as pecas da fazenda, na ordem em que o fazenda.py confere, previa e grava."""
from fazenda_partes.espantalho import espantalho
from fazenda_partes.flores import buque_grande, buque_pequeno, flor_unica
from fazenda_partes.horta import plantacao_cenoura, plantacao_milho, plantacao_repolho
from fazenda_partes.portoes import cerca_portao, cerca_portao_alta


def pecas():
    return {
        "plantacao_milho": plantacao_milho(),
        "plantacao_repolho": plantacao_repolho(),
        "plantacao_cenoura": plantacao_cenoura(),
        "espantalho": espantalho(),
        "cerca_portao": cerca_portao(),
        "cerca_portao_alta": cerca_portao_alta(),
        "flor_unica": flor_unica(),
        "buque_pequeno": buque_pequeno(),
        "buque_grande": buque_grande(),
    }
