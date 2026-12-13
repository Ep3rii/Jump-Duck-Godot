"""Todas as pecas do lote 11 (nome do PNG sem extensao -> imagem), na ordem da gravacao."""
import os

from revisao_11_fundos_partes.bandeira import bandeira, brasao
from revisao_11_fundos_partes.cores import N
from revisao_11_fundos_partes.grade import tira
from revisao_11_fundos_partes.passaro import passaro
from revisao_11_fundos_partes.sol import sol
from revisao_11_fundos_partes.tileset import tileset
from revisao_11_fundos_partes.tocha import tocha
from revisao_11_fundos_partes.vista import vista

QUADRO = {"fundo/sol": 48, "fundo/tocha": 16, "fundo/bandeira": 20, "fundo/passaro": 8,
          "fundo/janela_vista": 24}
ANIM = ("fundo/sol", "fundo/tocha", "fundo/bandeira", "fundo/passaro")


def pecas(arte):
    """arte: a pasta assets/sprites/arte (le o estandarte e o tileset de grama de la)."""
    brasao_do_estandarte = brasao(os.path.join(arte, "cenario", "estandarte.png"))
    return {
        "fundo/sol": tira([sol(i) for i in range(N)]),
        "fundo/tocha": tira([tocha(i) for i in range(N)]),
        "fundo/bandeira": tira([bandeira(i, brasao_do_estandarte) for i in range(N)]),
        "fundo/passaro": tira([passaro(i) for i in range(N)]),
        "fundo/janela_vista": tira([vista(a) for a in range(5)]),
        "tileset_grama": tileset(os.path.join(arte, "tileset_grama.png")),
    }
