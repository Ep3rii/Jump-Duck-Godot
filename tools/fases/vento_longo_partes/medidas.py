"""Medidas do Vento Forte (fase 8): em que linha fica cada andar dos quatro trechos.

  0 a 4   a torre das janelas, por dentro (9 linhas por andar);
  5 a 7   a muralha: um telhado (indice n) e, 7 linhas acima, o passeio no mesmo sentido;
  8 e 9   o vao dos cestos, com o mesmo telhado por baixo;
  depois  a chamine, 6 lances de 10 linhas, e o salao do alto."""
from gerar_partes.andar import Andar

COLUNAS, LINHAS = 60, 192
BASE = 187
ALTURA_JANELAS, ALTURA_MURALHA = 9, 7
PRIMEIRO_TELHADO = 5
PISO_DA_CHAMINE = 72
ALTURA_DO_LANCE = 10
LANCES_DA_CHAMINE = 6
PISO_DO_SALAO = PISO_DA_CHAMINE - ALTURA_DO_LANCE * LANCES_DA_CHAMINE
CEU = (PISO_DA_CHAMINE + 2, BASE - ALTURA_JANELAS * PRIMEIRO_TELHADO)  # linhas do lado de fora


def andar_da_janela(indice):
    return Andar(indice, BASE - ALTURA_JANELAS * indice, COLUNAS, ALTURA_JANELAS)


def pisos(f):
    """Os andares inteiros de cima a baixo; cada trecho abre so o que precisa. (Antes de tudo: a escada de
    um andar fura o piso do seguinte.)"""
    linhas = [andar_da_janela(i).piso for i in range(1, PRIMEIRO_TELHADO)]
    for linha in linhas + [telhado(i).piso for i in range(PRIMEIRO_TELHADO, 10)]:
        f.mapa.bloco(1, linha, COLUNAS - 2, linha)
    f.mapa.chao(1, COLUNAS - 2, BASE)


def telhado(indice):
    return Andar(indice, CEU[1] - 2 * ALTURA_MURALHA * (indice - PRIMEIRO_TELHADO), COLUNAS, ALTURA_MURALHA)


def passeio(indice):
    return Andar(indice, telhado(indice).piso - ALTURA_MURALHA, COLUNAS, ALTURA_MURALHA)
