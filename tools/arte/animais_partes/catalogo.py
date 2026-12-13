"""Os 4 bichos do lote antigo e as tiras de cada um."""
from animais_partes.galinha import GALINHA
from animais_partes.ovelha import OVELHA
from animais_partes.porco import PORCO
from animais_partes.vaca import VACA

BICHOS = [GALINHA, PORCO, VACA, OVELHA]


def pecas():
    return {b.nome: b.quadros() for b in BICHOS}


# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar do animais.py pula essas (senao
# regravaria a versao velha por cima da nova). As funcoes destas partes continuam valendo (o
# revisao_09 importa).
OBSOLETOS = {"galinha": "revisao_09", "ovelha": "revisao_09", "vaca": "revisao_09", "porco": "revisao_09"}
