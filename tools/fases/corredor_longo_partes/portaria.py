"""Trecho 1, a portaria: do brejo ao arco, o corredor com a primeira chave e a sala da guarda. A segunda
chave fica no fundo do porao, que passa por baixo do corredor: desce-se pela sala e sai-se no corredor."""
import itertools

from corredor_longo_partes.medidas import (ANDAR, BAYER4, F, FACHADA, PORTARIA, Y, gaviaozinho,
                                           pedra_na_lama)
from gerar_partes.tiles import meio, px

TETO = F - 9  # ultima linha do bloco do teto do corredor
PORAO = F + ANDAR
PORAO_COLUNAS = (48, 95)
ALCAPAO = (88, 92)  # 80 px: da para pular por cima
SAIDA_DO_PORAO = (56, 58)  # patamar fino no piso do corredor: atravessa-se por baixo


def _lado_de_fora(f, m):
    """Sem teto nem parede ate a fachada; chao de lama com lajes de pedra junto dela."""
    m.vazio(0, 0, FACHADA[0] - 1, m.rows - 1)
    brejo = f.camada("TerrenoBrejo", "brejo_solida")
    for col, lin in itertools.product(range(0, FACHADA[0]), range(F, m.rows)):
        destino = m if BAYER4[lin % 4][col % 4] / 16.0 < pedra_na_lama(col) else brejo
        destino.bloco(col, lin, col, lin)
    m.bloco(FACHADA[0], 0, FACHADA[1], F - 4)
    m.chao(FACHADA[0], FACHADA[1], F)


def monta_portaria(f):
    m = f.mapa
    _lado_de_fora(f, m)
    m.bloco(FACHADA[1] + 1, 2, PORTARIA[1], TETO)
    m.chao(23, 35, F)
    m.escada_sobe(36, F, 3)
    m.chao(39, 51, F - 3)
    m.escada_desce(52, F - 3, 3)
    m.chao(55, PORTARIA[1], F)
    m.vazio(PORAO_COLUNAS[0], F + 1, PORAO_COLUNAS[1], PORAO - 1)
    m.vazio(ALCAPAO[0], F, ALCAPAO[1], F)
    m.vazio(SAIDA_DO_PORAO[0], F, SAIDA_DO_PORAO[1], F)
    f.fundo.patamar(SAIDA_DO_PORAO[0], SAIDA_DO_PORAO[1], F)
    f.fundo.lance(50, PORAO, ANDAR - 1, 1)
    f.fundo.patamar(ALCAPAO[0], ALCAPAO[0] + 2, F + ANDAR // 2)  # divide a queda: 96 px ja machucam
    m.bloco(60, F - 3, 63, F - 3)  # ressalto da primeira chave (pulo duplo)
    f.fundo.patamar(70, 72, PORAO - 3)
    f.fundo.patamar(82, 84, F - 3)
    for coluna in (67, 97):  # parede em cima das portas trancadas
        m.bloco(coluna, TETO + 1, coluna, F - 4)
    for a, b, linha in [(FACHADA[0] + 1, 35, F), (39, 51, F - 3), (59, 66, F), (68, 87, F), (93, 96, F)]:
        m.tapete(a, b, linha)


def objetos_da_portaria(f):
    f.add("player", 72, Y)
    f.add("dica", meio(30), Y, texto="O CORREDOR DO REI LEVA À SALA DO TRONO.|A PATA ESTÁ PRESA LÁ NO ALTO DA TORRE!")
    f.add("chave", meio(61), px(F - 3))
    f.add("porta", px(67), Y, trancada=True)
    f.add("checkpoint", meio(70), Y)
    f.add("flor", meio(83), px(F - 3))
    f.add("flor", meio(71), px(PORAO - 3))
    f.add("chave", meio(49), px(PORAO))
    f.add("porta", px(97), Y, trancada=True)
    f.add("checkpoint", meio(99), Y)
    gaviaozinho(f, 45, F - 3)
    gaviaozinho(f, 77, F)
    gaviaozinho(f, 78, PORAO)
