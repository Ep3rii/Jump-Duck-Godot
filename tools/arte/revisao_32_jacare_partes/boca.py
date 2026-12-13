"""Miolo da boca aberta: garganta escura e lingua rosa deitada em cima da mandibula.
O dono achou que o vermelho chapado parecia um fundo e nao uma boca: agora o fundo e escuro
(mais escuro ainda perto da dobradica, onde a garganta afunda) e so a lingua tem cor."""
from revisao_32_jacare_partes.cores import GARGANTA, GARGANTA_FUNDA, LINGUA, LINGUA_ESC
from revisao_32_jacare_partes.medidas import HX
from revisao_32_jacare_partes.pixels import coluna, poe

FUNDO_ATE = HX + 2      # colunas da garganta funda (atras dos dentes de tras)
LINGUA_DESDE = HX + 2   # a lingua nasce no fundo da boca...
LINGUA_ATE = 81         # ...e a ponta fica atras dos dentes da frente
VAO_MINIMO_LINGUA_ALTA = 3   # com vao menor a lingua so tem a linha de baixo


def miolo_da_boca(cv, x, y0, y1):
    """Pinta o vao da boca da coluna x (linhas y0..y1, parte 'boca')."""
    coluna(cv, x, y0, y1, "boca", GARGANTA_FUNDA if x <= FUNDO_ATE else GARGANTA)
    if not LINGUA_DESDE <= x <= LINGUA_ATE or y1 == y0:
        return  # boca so entreaberta (1 linha): so a garganta escura aparece
    poe(cv, x, y1, LINGUA_ESC, "boca")
    ponta = x == LINGUA_ATE
    if y1 - y0 + 1 >= VAO_MINIMO_LINGUA_ALTA and not ponta:
        poe(cv, x, y1 - 1, LINGUA, "boca")
