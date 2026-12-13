"""As pecas desenhadas pelo lote 8 (grades de pixels), na ordem em que sao conferidas e gravadas."""
from revisao_08_cutscene_partes.casal import casal, le_tira
from revisao_08_cutscene_partes.coracao_grande import coracao_grande
from revisao_08_cutscene_partes.exclamacao import exclamacao
from revisao_08_cutscene_partes.flor_buque import buque_pequeno, flor_unica
from revisao_08_cutscene_partes.pata_animacoes import pata_tira
from revisao_08_cutscene_partes.sombra_gaviao import sombra_gaviao


def pecas(arte):
    """arte: pasta assets/sprites/arte (o casal sai dos quadros de pato_parado.png)."""
    return {
        "pata": pata_tira(),
        "casal_final": casal(le_tira(arte, "pato_parado")),
        "sombra_gaviao": sombra_gaviao(),
        "exclamacao": exclamacao(),
        "coracao_grande": coracao_grande(),
        "flor_unica": flor_unica(),
        "buque_pequeno": buque_pequeno(),
    }
