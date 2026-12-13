"""Todas as pecas do lote de objetos, na ordem da folha de previa e da gravacao."""
from objetos_partes.bandeiras import checkpoint, saida
from objetos_partes.brilho import brilho
from objetos_partes.mecanismos import pedra_cai, placa, porta, vento
from objetos_partes.placas_madeira import dica, seta
from objetos_partes.plantas import cipo, junco
from objetos_partes.portoes import portao_fazenda, portao_torre


def pecas():
    return {
        "porta": [porta(i) for i in range(5)],
        "placa": [placa(False), placa(True)],
        "saida": [saida(i) for i in range(16)],
        "checkpoint": [checkpoint(i) for i in range(17)],  # 0 apagado, 1..16 aceso
        "cipo": [cipo(i) for i in range(16)],
        "pedra_cai": [pedra_cai(False), pedra_cai(True)],
        "vento": [vento(False), vento(True)],
        "dica": [dica()],
        "seta": [seta()],
        "junco": [junco(i) for i in range(16)],
        "brilho": [brilho(i) for i in range(16)],
        "portao_fazenda": [portao_fazenda(i) for i in range(16)],
        "portao_torre": [portao_torre(i) for i in range(16)],
    }
