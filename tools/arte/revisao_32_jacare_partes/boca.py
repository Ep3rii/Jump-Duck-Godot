"""Miolo da boca aberta: garganta escura so no fundo e lingua rosa deitada em cima da mandibula.
O dono (com referencia) pediu a boca VAZADA na frente: entre as arcadas o cenario aparece
(pixel vazio) e o escuro fica so na garganta, perto da dobradica, com a borda curva: mais
comprida rente as gengivas e mais curta no meio do vao. O contorno 1 px das gengivas contra o
vazado sai sozinho em acabamento.contorno (pixel verde com vizinho vazio vira borda)."""
from revisao_32_jacare_partes.cores import GARGANTA, GARGANTA_FUNDA, LINGUA, LINGUA_ESC
from revisao_32_jacare_partes.medidas import HX
from revisao_32_jacare_partes.pixels import poe

FUNDO_ATE = HX + 2        # colunas da garganta funda (atras dos dentes de tras)
GARGANTA_ATE = HX + 7     # fim do escuro no meio do vao (mais ou menos o terco de tras)
# quanto o escuro avanca a mais na 1a, 2a e 3a linha a partir de cada gengiva (borda curva)
AVANCO_RENTE_GENGIVA = (3, 2, 1)
LINGUA_DESDE = HX + 2     # a lingua nasce no fundo da boca...
LINGUA_ATE = GARGANTA_ATE + 2   # ...e a ponta fica dentro da garganta escura
VAO_MINIMO_LINGUA_ALTA = 3   # com vao menor a lingua so tem a linha de baixo


def fim_da_garganta(y, y0, y1):
    """Ultima coluna escura da linha y de um vao que vai de y0 a y1."""
    rente = min(y - y0, y1 - y)
    avanco = AVANCO_RENTE_GENGIVA[rente] if rente < len(AVANCO_RENTE_GENGIVA) else 0
    return GARGANTA_ATE + avanco


def miolo_da_boca(cv, x, y0, y1):
    """Pinta a garganta da coluna x (linhas y0..y1, parte 'boca'); o resto do vao fica vazio."""
    cor = GARGANTA_FUNDA if x <= FUNDO_ATE else GARGANTA
    for y in range(y0, y1 + 1):
        if x <= fim_da_garganta(y, y0, y1):
            poe(cv, x, y, cor, "boca")
    if not LINGUA_DESDE <= x <= LINGUA_ATE or y1 == y0:
        return  # boca so entreaberta (1 linha): so a garganta escura aparece
    poe(cv, x, y1, LINGUA_ESC, "boca")
    ponta = x == LINGUA_ATE
    if y1 - y0 + 1 >= VAO_MINIMO_LINGUA_ALTA and not ponta:
        poe(cv, x, y1 - 1, LINGUA, "boca")
