"""Medidas do Corredor do Rei longo (fase 5, scenes/fase4.tscn): linhas e colunas de cada trecho."""
from gerar_partes.tiles import px

COLUNAS, LINHAS = 400, 24
F = 21  # linha da superficie do chao (3 linhas abaixo dele, como as outras salas da torre)
Y = px(F)
# Comeco ao ar livre: o fim do brejo (fase3) chega na base da torre (ver mescla_fim LAJES_SEGUINTE)
FACHADA = (19, 22)  # colunas da fachada; o arco de 3 blocos fica embaixo dela
SOLEIRA = FACHADA[0] - 2  # dali para a direita, pedra inteira (sem tijolo salpicado na lama)
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# Trechos (colunas): portaria, biblioteca, salao dos lustres e antecamara
PORTARIA, BIBLIOTECA, LUSTRES, ANTECAMARA = (23, 99), (100, 199), (200, 289), (290, 399)
# Teto de cada trecho: ultima linha do bloco do teto (a superficie de baixo fica na linha seguinte)
TETO_CORREDOR = F - 9  # portaria ate o buraco
TETO_LUSTRES = F - 11  # os lustres pendem daqui
TETO_ANTECAMARA = F - 12
# Grades levadicas: quadros abertas depois que a placa solta (decisao do dono: 4 s)
GRADE_SEGURA = 240


def pedra_na_lama(col):
    """Fracao de pedra no chao do lado de fora (mesma regra que o mescla_fim confere na emenda)."""
    return 1.0 if col >= SOLEIRA else 0.0
