"""Lista das pecas do lote: nome do PNG -> (quadros, linhas, animada)."""
from revisao_34_torre_decor_partes.cores import N
from revisao_44_torre_andares_partes.gaiola import gaiola
from revisao_44_torre_andares_partes.janela_quebrada import janela_quebrada
from revisao_44_torre_andares_partes.moveis import mesa_mapa, vasos
from revisao_44_torre_andares_partes.parede_poco import parede_poco
from revisao_44_torre_andares_partes.paredes_gastas import parede_escadaria, parede_vento
from revisao_44_torre_andares_partes.paredes_nobres import parede_corredor, parede_trono
from revisao_44_torre_andares_partes.quadros_parede import quadros


def pecas():
    return {
        "fundo/parede_corredor": ([parede_corredor()], 1, False),
        "fundo/parede_trono": ([parede_trono()], 1, False),
        "fundo/parede_escadaria": ([parede_escadaria()], 1, False),
        "fundo/parede_vento": ([parede_vento()], 1, False),
        "fundo/parede_poco": ([parede_poco()], 1, False),
        "cenario/quadros": (quadros(), 1, False),
        "cenario/janela_quebrada": ([janela_quebrada(q) for q in range(N)], 1, True),
        "cenario/vaso": (vasos(), 1, False),
        "cenario/mesa_mapa": ([mesa_mapa()], 1, False),
        "cenario/gaiola": ([gaiola(q) for q in range(N)], 1, True),
    }
