"""As pecas do lote 6, na ordem de gravacao: nome do PNG -> linhas de quadros."""
from revisao_06_mecanismos_partes.checkpoint import checkpoint
from revisao_06_mecanismos_partes.cipo import cipo
from revisao_06_mecanismos_partes.dica import dica
from revisao_06_mecanismos_partes.fechadura import fechadura_abrir
from revisao_06_mecanismos_partes.junco import junco
from revisao_06_mecanismos_partes.pedra_esfarela import pedra_esfarela
from revisao_06_mecanismos_partes.pedra_racha import pedra_racha
from revisao_06_mecanismos_partes.placa import placa
from revisao_06_mecanismos_partes.porta import porta_abrir
from revisao_06_mecanismos_partes.vento import vento_h, vento_v


def pecas():
    vh = vento_h()
    return {
        "porta_abrir": [porta_abrir()],
        "fechadura_abrir": [fechadura_abrir()],
        "pedra_cai": [pedra_racha(), pedra_esfarela()],
        "placa": [placa()],
        "cipo": [cipo()],
        "junco": [junco()],
        "vento": [vh, vento_v(vh)],
        "checkpoint": [checkpoint()],
        "dica": [dica()],
    }
