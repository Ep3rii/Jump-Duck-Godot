"""Todas as pecas do lote 3 por nome de arquivo: cada uma e uma lista de linhas de quadros."""
from revisao_03_itens_partes.brilhos import brilho, brilho_mini
from revisao_03_itens_partes.chaves import chave, chave_dourada
from revisao_03_itens_partes.coracao_forma import vida
from revisao_03_itens_partes.coracao_hud import coracao_ganhar, coracao_pulsar
from revisao_03_itens_partes.coracao_racha import coracao_perder
from revisao_03_itens_partes.estrelas import estrela, estrela_ganha
from revisao_03_itens_partes.feno import feno
from revisao_03_itens_partes.flor import flor


def pecas(arte):
    """'arte' = assets/sprites/arte/ (o coracao e o feno partem dos PNG ja gravados la)."""
    return {
        "chave": [chave()],
        "chave_dourada": [chave_dourada()],
        "vida": [vida()],
        "flor": [flor()],
        "brilho": [brilho()],
        "brilho_mini": [brilho_mini()],
        "coracao_hud": [coracao_ganhar(arte), coracao_perder(arte), coracao_pulsar(arte)],
        "estrela_ganha": [estrela_ganha()],
        "estrela": [[estrela(True), estrela(False)]],
        "feno": [[feno(arte)]],
    }
