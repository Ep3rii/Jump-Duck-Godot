"""Tiles da Sala do Trono longa: banquete, adega, claustro, antessala e a arena do duelo."""
from trono_longo_partes.medidas import (ADEGA, ADEGA_ALTO, ADEGA_BAIXO, ADEGA_MEIO, ANTESSALA, ARENA,
                                        BANQUETE, CLAUSTRO, F, PRATELEIRA, SUBIDA, TETO_ADEGA,
                                        TETO_BANQUETE, TETO_SALA)

FOSSOS_DO_BANQUETE = [(36, 46), (66, 76)]  # 176 px: nem o pulo duplo passa sem as lajes soltas
BACIA = (212, 245)  # a fonte do claustro: agua da linha F + 1 ate F + 4
PEDESTAL = (226, 231)  # ponte baixa da fonte: so se passa mergulhando por baixo


def _banquete(m):
    m.bloco(BANQUETE[0] + 1, 2, BANQUETE[1], TETO_BANQUETE)
    m.chao(0, FOSSOS_DO_BANQUETE[0][0] - 1, F)
    m.chao(FOSSOS_DO_BANQUETE[0][1] + 1, FOSSOS_DO_BANQUETE[1][0] - 1, F)
    m.chao(FOSSOS_DO_BANQUETE[1][1] + 1, BANQUETE[1], F)
    m.bloco(56, F - 5, 60, F - 5)  # ressalto da flor, alcancado de cima da segunda mesa


def _adega(m):
    """Desce ao andar de baixo e sobe em degraus ate o andar alto, de onde os barris rolam."""
    m.bloco(ADEGA[0], 2, ADEGA[1], TETO_ADEGA)
    m.escada_desce(ADEGA[0], F, ADEGA_BAIXO - F)
    m.chao(106, 135, ADEGA_BAIXO)
    m.escada_sobe(136, ADEGA_BAIXO, ADEGA_BAIXO - ADEGA_MEIO)
    m.chao(140, 155, ADEGA_MEIO)
    m.escada_sobe(156, ADEGA_MEIO, ADEGA_MEIO - ADEGA_ALTO)
    m.chao(160, 187, ADEGA_ALTO)
    m.escada_desce(188, ADEGA_ALTO, F - ADEGA_ALTO)
    m.chao(190, ADEGA[1], F)
    # a prateleira com o nicho da pena, fechado pela parede fragil (objetos.py) na coluna 161
    m.bloco(158, PRATELEIRA, 177, PRATELEIRA)
    m.bloco(157, PRATELEIRA - 3, 161, PRATELEIRA - 3)
    m.bloco(157, PRATELEIRA - 2, 157, PRATELEIRA - 1)


def _claustro(f, m):
    m.vazio(CLAUSTRO[0], 0, CLAUSTRO[1], 1)  # sem teto: o ceu (Fundo.ceu_aberto) e a garoa
    m.chao(CLAUSTRO[0], BACIA[0] - 1, F)
    m.chao(BACIA[0], BACIA[1], F + 5)
    m.chao(BACIA[1] + 1, CLAUSTRO[1], F)
    m.bloco(255, F - 3, 258, F - 3)  # ressalto da flor
    # o pedestal fica na frente da linha da agua (como as paredes do covil da fase 4)
    f.camada("Pedestal", "pedra_solida", z=-470).bloco(PEDESTAL[0], F - 6, PEDESTAL[1], F + 2)


def _sala_e_arena(m):
    m.bloco(ANTESSALA[0], 2, m.cols - 1, TETO_SALA)
    m.chao(ANTESSALA[0], 321, F)
    m.escada_sobe(322, F, 3)
    m.chao(325, 343, F - 3)
    m.escada_desce(344, F - 3, 3)
    m.chao(347, SUBIDA - 1, F)
    for col in ARENA:  # portoes com lintel em cima
        m.bloco(col, TETO_SALA + 1, col, F - 4)
    m.escada_sobe(SUBIDA, F, 3)
    m.chao(SUBIDA + 3, m.cols - 2, F - 3)


def _tapetes(m):
    m.tapete(0, FOSSOS_DO_BANQUETE[0][0] - 1, F, ponta_esq=False)  # emenda com o fim do corredor
    for a, b, linha in [(47, 65, F), (77, 99, F), (ANTESSALA[0], 321, F), (325, 343, F - 3),
                        (347, ARENA[0] - 1, F), (ARENA[0] + 1, ARENA[1] - 1, F), (ARENA[1] + 1, SUBIDA - 1, F)]:
        m.tapete(a, b, linha)
    m.tapete(SUBIDA + 3, m.cols - 1, F - 3, ponta_dir=False)  # ate a borda: emenda com a escadaria


def monta_terreno(f):
    m = f.mapa
    m.moldura()
    _banquete(m)
    _adega(m)
    _claustro(f, m)
    _sala_e_arena(m)
    _tapetes(m)
    f.abertura(0, F)
    f.abertura(m.cols - 1, F - 3)
