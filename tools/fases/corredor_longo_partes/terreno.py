"""Tiles do Corredor do Rei longo: lado de fora, os quatro trechos e os tapetes."""
import itertools

from corredor_longo_partes.medidas import (ANTECAMARA, BAYER4, F, FACHADA, LUSTRES, PORTARIA,
                                           TETO_ANTECAMARA, TETO_CORREDOR, TETO_LUSTRES, pedra_na_lama)

FOSSO = (208, 259)  # colunas sem chao no Salao dos Lustres


def _lado_de_fora(f, m):
    """Sem teto nem parede ate a fachada; chao de lama com lajes de pedra junto dela."""
    m.vazio(0, 0, FACHADA[0] - 1, m.rows - 1)
    brejo = f.camada("TerrenoBrejo", "brejo_solida")
    for col, lin in itertools.product(range(0, FACHADA[0]), range(F, m.rows)):
        destino = m if BAYER4[lin % 4][col % 4] / 16.0 < pedra_na_lama(col) else brejo
        destino.bloco(col, lin, col, lin)
    m.bloco(FACHADA[0], 0, FACHADA[1], F - 4)
    m.chao(FACHADA[0], FACHADA[1], F)


def _portaria(f, m):
    """Escada, ressalto da chave, porta trancada, buraco e a sala da guarda (lances ate o nicho)."""
    m.bloco(FACHADA[1] + 1, 2, 75, TETO_CORREDOR)
    m.chao(23, 35, F)
    m.escada_sobe(36, F, 3)
    m.chao(39, 51, F - 3)
    m.escada_desce(52, F - 3, 3)
    m.chao(55, 72, F)
    m.bloco(59, F - 3, 62, F - 3)  # ressalto da chave (pulo duplo)
    m.bloco(67, TETO_CORREDOR, 67, F - 4)  # parede em cima da porta trancada
    m.chao(76, PORTARIA[1], F)  # (73-75: buraco)
    patamar = f.fundo.lance(78, F, 5, 1)
    f.fundo.patamar(patamar[0], 86, F - 5)
    topo = f.fundo.lance(86, F - 5, 5, -1)
    f.fundo.patamar(77, topo[0], F - 10)  # o nicho da segunda chave
    m.bloco(97, 2, 97, F - 4)  # parede em cima da segunda porta


def _biblioteca(f, m):
    """Estantes que sobem em degraus de pulo duplo, a estante macica e a galeria do outro lado."""
    m.chao(100, 199, F)
    patamar = f.fundo.lance(104, F, 4, 1)
    f.fundo.patamar(patamar[0], 113, F - 4)
    f.fundo.patamar(117, 122, F - 7)
    f.fundo.patamar(126, 131, F - 10)
    m.bloco(134, F - 9, 137, F)  # estante macica: so se passa por cima
    f.fundo.patamar(138, 160, F - 9)  # galeria
    m.bloco(176, F - 5, 179, F - 5)  # prateleira alta: duas caixas empilhadas


def _lustres(f, m):
    m.bloco(LUSTRES[0], 2, LUSTRES[1], TETO_LUSTRES)
    m.chao(LUSTRES[0], FOSSO[0] - 1, F)
    m.chao(FOSSO[1] + 1, LUSTRES[1], F)
    m.bloco(236, F - 4, 238, F - 4)  # ressalto da flor sobre a plataforma movel
    m.bloco(271, TETO_LUSTRES + 1, 271, F - 4)  # parede em cima da primeira grade


def _antecamara(f, m):
    """Escadaria grande, a segunda grade e a porta da placa ate a sala do trono."""
    m.bloco(ANTECAMARA[0], 2, ANTECAMARA[1], TETO_ANTECAMARA)
    m.chao(ANTECAMARA[0], 297, F)
    m.escada_sobe(298, F, 5)
    m.chao(303, 330, F - 5)
    m.escada_desce(331, F - 5, 5)
    m.chao(336, ANTECAMARA[1], F)
    for col in (338, 374):  # parede em cima da segunda grade e da porta da placa
        m.bloco(col, TETO_ANTECAMARA + 1, col, F - 4)


def _tapetes(m):
    for a, b, linha in [(FACHADA[0] + 1, 35, F), (39, 51, F - 3), (55, 66, F), (68, 72, F),
                        (76, 96, F), (260, 289, F), (290, 297, F), (303, 330, F - 5),
                        (336, 373, F)]:
        m.tapete(a, b, linha)
    m.tapete(375, m.cols - 1, F, ponta_dir=False)  # ate a borda: emenda com a sala do trono


def monta_terreno(f):
    m = f.mapa
    m.moldura()
    _lado_de_fora(f, m)
    _portaria(f, m)
    _biblioteca(f, m)
    _lustres(f, m)
    _antecamara(f, m)
    _tapetes(m)
    f.abertura(m.cols - 1, F)
