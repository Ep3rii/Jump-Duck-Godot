"""Medidas da Sala do Trono longa (fase 6, scenes/fase5.tscn): linhas e colunas de cada trecho."""
from gerar_partes.tiles import px

COLUNAS, LINHAS = 400, 30
F = 21  # superficie do chao do banquete, do claustro e da sala (a adega desce ate F + 6)
Y = px(F)
BANQUETE, ADEGA, CLAUSTRO, ANTESSALA = (0, 99), (100, 199), (200, 299), (300, 359)
# a arena do duelo de sempre (24 colunas, como na fase antiga) e a subida ate a placa
ARENA = (360, 383)
SUBIDA = 386
# ultima linha do bloco do teto de cada trecho (o claustro nao tem teto)
TETO_BANQUETE = F - 11
TETO_ADEGA = F - 9
TETO_SALA = F - 14  # a arena tem os mesmos 208 px de altura da antiga
# andares da adega (superficie): o barril rola do de cima para o de baixo
ADEGA_ALTO, ADEGA_MEIO, ADEGA_BAIXO = F - 2, F + 2, F + 6
PRATELEIRA = F - 5  # a prateleira da pena, em cima do andar alto
