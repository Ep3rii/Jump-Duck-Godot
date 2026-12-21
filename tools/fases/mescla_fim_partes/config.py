"""Tabelas do mescla_fim.py: fases, colunas de cada mescla, tilesets e ordens de Bayer."""

PEDRA_TRES = "res://assets/tilesets/pedra_solida.tres"
PEDRA_ID = "mescla_pedra"
# ordem de Bayer 1D (16 degraus): a coluna entra quando o limiar fica abaixo do avanco
BAYER = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15]
TERRA = [(1, 3), (1, 5), (2, 5), (1, 3), (0, 5), (1, 3), (3, 5)]  # blocos de terra (grama)

# fase: entrada andando, tema, tema seguinte, (tipo do chao, coluna onde a mescla comeca,
# coluna onde fica inteira), aberturas [(coluna, linha)]
# Temas (parallax.gd): 1 Fazenda, 2 Caminho, 3 Lago, 4 Pantano, 5 Base da torre, 10 Poco, 11 Topo
#        12 Brejo, 13 Brejo fundo (cadeia do brejo: ver o comeco do parallax.gd)
FASES = {
    "tutorial": (False, 1, 2, ("terra", 186, 194), []),
    # brejo inteiro a partir da coluna 390 (a lagoa), bem antes da ultima tela, que e igual
    # ao comeco da fase2. Mescla curta: em 80 colunas sobravam blocos de lama enterrados na terra
    "fase1": (True, 2, 12, ("brejo", 376, 390), []),
    "fase2": (True, 12, 13, ("nenhum", 0, 0), []),
    # lajes: pedido 2026-12-13 (transicao da entrada da torre): sem lajes de pedra salpicadas na
    # lama; o fim do brejo e so lama (a mescla comeca depois da ultima coluna: fracao 0) e a fase4
    # continua na lama ate a soleira de pedra da fachada
    "fase3": (True, 13, 5, ("lajes", 108, 109), []),
}
# (a fase8 saiu daqui: desde 2026-12-13 ela e gerada por gerar.py + fases_torre_partes.poco_alto,
# que ja faz o tapete do comeco e do fim)
# tipo "lajes": fase seguinte (que comeca ao ar livre com tema_anterior) e a fracao de pedra da
# coluna 0 dela (corredor_do_rei._pedra_na_lama(0)), para conferir a emenda
LAJES_SEGUINTE = {"fase3": ("fase4", 0.0)}
# tamanho da tela e folga da camera (tela_janela.gd TELA, camera.gd OFF_X), para achar a camera do 1o quadro
TELA_W = 384.0
CAMERA_OFF_X = 2.0
# tipo "brejo": estrada do comeco (inteira antes de e0, some ate e1) e grama umida (comeca em
# u0, inteira de u1 em diante); o brejo usa as colunas de FASES (b0, b1)
MESCLA_BREJO = {"fase1": {"estrada": (9, 17), "umida": (200, 330)}}
# hora e distancia da torre do Parallax principal: as mesmas do tema da fase em parallax.gd
# (Caminho = dia/longe, Brejo = brejo/media, Brejo fundo = brejo/perto), para o comeco da fase
# bater com o fim da anterior
PAISAGEM = {"fase1": (1, 1), "fase2": (5, 2), "fase3": (5, 3)}
UMIDA_TRES = "res://assets/tilesets/grama_umida_solida.tres"
UMIDA_ID = "mescla_umida"
BREJO_TRES = "res://assets/tilesets/brejo_solida.tres"
BREJO_ID = "mescla_brejo"


# Bayer 4x4 (16 degraus) para o quadriculado celula a celula
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# alcance da paisagem que muda (parallax.gd 'transicao'), quando o padrao (768) nao serve:
# fase1: campo -> brejo depois da ponte quebrada; fase3: a parede da torre so comeca a
# aparecer depois da arena do jacare (o meio da arena fica a 416 px do ponto onde a camera para
# na placa), para nao cobrir a luta de quadriculado
TRANSICAO = {"fase1": 1600, "fase3": 400}
