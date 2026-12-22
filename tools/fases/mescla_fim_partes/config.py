"""Tabelas do mescla_fim.py: fases, colunas de cada mescla, tilesets e ordens de Bayer."""

from jacare_longo_partes.relevo import COLS as FIM_DO_JACARE

PEDRA_TRES = "res://assets/tilesets/pedra_solida.tres"
PEDRA_ID = "mescla_pedra"
# ordem de Bayer 1D (16 degraus): a coluna entra quando o limiar fica abaixo do avanco
BAYER = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
TERRA = [(1, 3), (1, 5), (2, 5), (1, 3), (0, 5), (1, 3), (3, 5)]  # blocos de terra (grama)

# fase: entrada andando, (tipo do chao, coluna onde a mescla comeca,
# coluna onde fica inteira), aberturas [(coluna, linha)]
# (o fundo de cada fase e o no Fundo da propria cena; aqui so o chao)
FASES = {
    "tutorial": (False, ("terra", 186, 194), []),
    # brejo inteiro a partir da coluna 520 (a lagoa), bem antes da ultima tela, que e igual
    # ao comeco da fase2. Mescla curta: em 80 colunas sobravam blocos de lama enterrados na terra
    "fase1": (True, ("brejo", 506, 520), []),
    "fase2": (True, ("nenhum", 0, 0), []),
    # lajes: pedido 2026-12-13 (transicao da entrada da torre): sem lajes de pedra salpicadas na
    # lama; o fim do brejo e so lama (a mescla comeca depois da ultima coluna: fracao 0) e a fase4
    # continua na lama ate a soleira de pedra da fachada
    "fase3": (True, ("lajes", FIM_DO_JACARE, FIM_DO_JACARE + 1), []),
}
# (a fase8 saiu daqui: ela e gerada por poco_longo.py,
# que ja faz o tapete do comeco e do fim)
# tipo "lajes": fase seguinte (que comeca ao ar livre) e a fracao de pedra da
# coluna 0 dela (corredor_longo_partes.medidas.pedra_na_lama(0)), para conferir a emenda
LAJES_SEGUINTE = {"fase3": ("fase4", 0.0)}
# tipo "brejo": estrada do comeco (inteira antes de e0, some ate e1) e grama umida (comeca em
# u0, inteira de u1 em diante); o brejo usa as colunas de FASES (b0, b1)
MESCLA_BREJO = {"fase1": {"estrada": (9, 17), "umida": (300, 460)}}
UMIDA_TRES = "res://assets/tilesets/grama_umida_solida.tres"
UMIDA_ID = "mescla_umida"
PILAR_ATE = 8  # colunas: ilha estreita assim nao mistura dois chaos
BREJO_TRES = "res://assets/tilesets/brejo_solida.tres"
BREJO_ID = "mescla_brejo"


# Bayer 4x4 (16 degraus) para o quadriculado celula a celula
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
