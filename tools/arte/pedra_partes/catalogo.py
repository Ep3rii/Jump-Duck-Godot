"""Pecas do tileset de pedra para tools/arte/previa16.py."""
from pedra_partes.folha import folha_para_salvar
from tileset_novos_partes.folha import folha_para_salvar as folha_da_grama_para_salvar


def pecas():
    """As duas folhas de tileset (grama e pedra) como o save() as receberia."""
    return {"tileset_grama": folha_da_grama_para_salvar(), "tileset_pedra": folha_para_salvar()}
