"""Todas as tiras do pato em 16x16, na ordem da previa e da gravacao."""
from pato16_partes.coragem import coragem
from pato16_partes.dano_morte import dano, morte
from pato16_partes.mergulho import mergulhando
from pato16_partes.movimento import FALL16, correndo, no_ar
from pato16_partes.olhar import olhando
from pato16_partes.parado import parado
from pato_partes.asa import APEX3, JUMP3


def pecas():
    return {
        "pato_coragem": coragem(),
        "pato_olhando_cima": olhando("cima"),
        "pato_olhando_baixo": olhando("baixo"),
        "pato_parado": parado(),
        "pato_correndo": correndo(),
        "pato_pulando": no_ar(JUMP3, False),
        "pato_apice": no_ar(APEX3, False),
        "pato_caindo": no_ar(FALL16, True, True),  # pes trocam de pose junto com a asa
        "pato_dano": dano(),
        "pato_morte": morte(),
        "pato_mergulhando": mergulhando(),
    }
