"""Catalogo das tiras do lote: nome do arquivo, funcao que gera os 16 quadros e fps da previa."""
from revisao_01_pato_partes.agua import boiando, mergulhando, nadando
from revisao_01_pato_partes.anim_ar import apice, caindo, pousando, pulando, pulo_duplo
from revisao_01_pato_partes.anim_chao import (andando, carregando_correndo, carregando_parado, correndo,
                                              empurrando, parado)
from revisao_01_pato_partes.boneco import pato
from revisao_01_pato_partes.coragem_susto import coragem, susto
from revisao_01_pato_partes.dano_morte import dano, morte
from revisao_01_pato_partes.escalando import escalando
from revisao_01_pato_partes.festa import comemora, tonto
from revisao_01_pato_partes.flores import entrega, oferece_flor, pega_flor


def grade(qs):
    """As animacoes devolvem poses (dicionario) ou quadros prontos: tudo vira grade."""
    return [pato(q) if isinstance(q, dict) else q for q in qs]


PECAS = [
    # nome do arquivo, funcao, fps da previa
    ("pato_parado", parado, 8),
    ("pato_andando", andando, 12),
    ("pato_correndo", correndo, 32),
    ("pato_pulando", pulando, 32),
    ("pato_apice", apice, 48),
    ("pato_caindo", caindo, 21),
    ("pato_pulo_duplo", pulo_duplo, 32),
    ("pato_pousando", pousando, 48),
    ("pato_nadando", nadando, 16),
    ("pato_boiando", boiando, 8),
    ("pato_mergulhando", mergulhando, 16),
    ("pato_escalando", escalando, 12),
    ("pato_carregando_parado", carregando_parado, 8),
    ("pato_carregando_correndo", carregando_correndo, 24),
    ("pato_empurrando", empurrando, 10),
    ("pato_dano", dano, 32),
    ("pato_morte", morte, 16),
    ("pato_coragem", coragem, 12),
    ("pato_susto", susto, 16),
    ("pato_oferece_flor", oferece_flor, 12),
    ("pato_pega_flor", pega_flor, 12),
    ("pato_entrega", entrega, 12),
    ("pato_comemora", comemora, 16),
    ("pato_tonto", tonto, 12),
]
SEM_LACO = {"pato_pulando", "pato_apice", "pato_pulo_duplo", "pato_pousando", "pato_dano",
            "pato_morte", "pato_coragem", "pato_susto", "pato_oferece_flor", "pato_pega_flor",
            "pato_entrega"}
