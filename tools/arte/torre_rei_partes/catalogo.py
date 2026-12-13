"""Todas as pecas do torre_rei.py por nome (listas de quadros)."""
from torre_rei_partes.chave import chave_dourada
from torre_rei_partes.estandarte import estandarte
from torre_rei_partes.porta_trono import porta_trono_grande
from torre_rei_partes.tapete import tapete
from torre_rei_partes.torre_longe import torre_muito_longe
from torre_rei_partes.trono import trono


def pecas():
    return {
        "porta_trono_grande": porta_trono_grande(),
        "chave_dourada": chave_dourada(),
        "torre_muito_longe": torre_muito_longe(),
        "trono": trono(),
        "estandarte": estandarte(),
        "tapete": tapete(),
    }
