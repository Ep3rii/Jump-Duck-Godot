"""Todas as pecas do lote de itens, na ordem da gravacao (previa16 chama itens.pecas())."""
import os

from itens_partes.chave_caixa_feno import caixa, chave, feno
from itens_partes.estrelas import estrela, estrela_mini
from itens_partes.flor_coracao import coracao, flor
from pixelkit.canvas import Canvas

# sprites originais do GameMaker (referencia): tools/arte/originais
ORIGINAIS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "originais")


def tira(quadros):
    return tira_n(quadros, 32)


def tira_n(quadros, lado):
    cv = Canvas(lado * len(quadros), lado)
    for i, q in enumerate(quadros):
        cv.blit(q, i * lado, 0)
    return cv


def pecas():
    return {
        "flor": tira([flor(i) for i in range(16)]),
        "coracao": tira([coracao(ORIGINAIS, True), coracao(ORIGINAIS, False)]),
        "chave": chave(),
        "caixa": caixa(),
        "feno": feno(),
        "estrela": tira([estrela(True), estrela(False)]),
        "estrela_mini": tira_n([estrela_mini(True), estrela_mini(False)], 18),
    }
