"""Medidas da Escadaria (fase 7): o andar de cada numero e os pisos da parte alta. As pecas de um
andar ficam em gerar_partes/andar.py."""
from gerar_partes.andar import Andar

COLUNAS, LINHAS = 40, 237
ANTIGA = 156  # a base da fase (a escadaria antiga) desceu estas linhas
ALTURA = 9  # linhas de um piso ao seguinte
ANDARES = 19  # o ultimo e o salao da saida


def andar_da_escadaria(indice):
    return Andar(indice, 16 + ANTIGA - ALTURA * indice, COLUNAS, ALTURA)


def pisos(f):
    """Um piso inteiro por andar; cada trecho abre so o que precisa."""
    for indice in range(1, ANDARES):
        piso = andar_da_escadaria(indice).piso
        f.mapa.bloco(1, piso, 38, piso)
