"""Relevo do Jacare Gigante (jacare_longo.py): chao, lagos, aqueduto, travessia, covil e arena.

Alturas em blocos ACIMA DA LINHA D'AGUA (altura 0 = chao rente a ela, linha BASE); negativo = fundo de
lago. BASE, a fundura dos lagos e o desenho da arena sao os da arena de sempre: a luta nao mudou, so andou
ARENA_ANDOU colunas para a direita (proposta aprovada em 2026-12-21)."""

T = 16
COLS = 400   # 6400 px (eram 1728)
ROWS = 26
BASE = 19
ARENA_ANDOU = 292

# (coluna inicial, coluna final, altura)
CHAO = [
    # --- 1. TERRITORIO: rastros, jacares comuns e a sombra que passa
    (0, 15, 0), (16, 27, -4), (28, 33, 1), (34, 36, 3), (37, 44, 1),
    (45, 60, -5), (61, 70, 0),          # checkpoint 1
    (71, 88, -5),                       # a sombra atravessa este lago uma vez
    (89, 96, 0), (97, 104, 1),          # checkpoint 2
    # --- 2. AQUEDUTO: por cima da agua em que a sombra ronda (as pedras ficam em PEDRAS)
    (105, 109, 3), (110, 159, -5), (160, 163, -5), (164, 198, -5), (199, 204, 3),
    # --- 3. TRAVESSIA: tres lagos so com troncos; as ilhas sao seguras
    (205, 212, 0),                      # checkpoint 4
    (213, 237, -5), (238, 243, 1),      # checkpoint 5
    (244, 267, -5), (268, 272, 1),
    (273, 296, -5),
    # --- 4. COVIL: caverna de lama
    (297, 311, 0), (312, 316, 2), (317, 327, -4), (328, 342, 0),   # checkpoint 6
    # --- ARENA (o mesmo desenho de antes)
    (343, 372, -5),
    (373, COLS - 1, 0),
]
LAJES = []
# pedra do aqueduto, no tileset da torre: (coluna inicial, coluna final, altura do topo, altura da base)
PEDRAS = [
    (105, 109, 3, -6),
    (160, 163, 16, -6),                 # a torre partida: so se passa por cima, com a caixa
    (164, 166, 13, 10),
    (199, 204, 3, -6),
]
LAGOS = [
    ("LagoDosRastros", 16, 27), ("LagoDosJacares", 45, 60), ("LagoDaSombra", 71, 88),
    ("LagoDoAqueduto1", 110, 159), ("LagoDoAqueduto2", 164, 198),
    ("Travessia1", 213, 237), ("Travessia2", 244, 267), ("Travessia3", 273, 296),
    ("PocoDoCovil", 317, 327), ("Arena", 343, 372),
]
MANGUES = [("RaizesMangue1", 52, 2, 0)]
# (no, coluna, blocos de largura[, defasagem do balanco])
TRONCOS = [
    ("Tronco1", 20, 3), ("Tronco2", 47, 2), ("Tronco3", 57, 2),
    ("Tronco4", 73, 3), ("Tronco5", 79, 3), ("Tronco6", 85, 2),
    # travessia: 3 blocos de agua entre eles (um pulo simples), como na arena
    ("Travessia1a", 215, 2), ("Travessia1b", 220, 2, 0.3), ("Travessia1c", 225, 2, 0.6), ("Travessia1d", 230, 2, 0.1),
    ("Travessia1e", 235, 2, 0.5),
    ("Travessia2a", 246, 2), ("Travessia2b", 251, 2, 0.4), ("Travessia2c", 256, 2, 0.8), ("Travessia2d", 261, 2, 0.2),
    ("Travessia2e", 265, 2, 0.6),
    ("Travessia3a", 275, 2), ("Travessia3b", 280, 2, 0.35), ("Travessia3c", 285, 2, 0.7), ("Travessia3d", 290, 2, 0.15),
    ("Travessia3e", 294, 2, 0.5),
    ("TroncoArena1", 54 + ARENA_ANDOU, 2), ("TroncoArena2", 59 + ARENA_ANDOU, 2, 0.35),
    ("TroncoArena3", 64 + ARENA_ANDOU, 2, 0.7), ("TroncoArena4", 69 + ARENA_ANDOU, 2, 0.15),
    ("TroncoArena5", 74 + ARENA_ANDOU, 2, 0.55),
]
# tabuleiros com arcos (largura 4k + 1): (no, coluna, largura, altura do topo, estilo)
PASSARELAS = [
    ("Arcos1", 111, 9, 6, "aqueduto"), ("Arcos2", 131, 9, 9, "aqueduto"), ("Arcos3", 147, 13, 12, "aqueduto"),
    ("Arcos4", 180, 9, 9, "aqueduto"),
]
# pedras soltas de 2 blocos: (no, coluna, altura do topo, material)
QUE_CAEM = [("PedraSolta1", 122, 7, "pedra"), ("PedraSolta2", 126, 8, "pedra"), ("PedraSolta3", 191, 7, "pedra"),
            ("PedraSolta4", 195, 5, "pedra")]
# plataformas moveis de 3 blocos: (no, coluna, altura do topo, desloca em blocos (x, para cima))
PLATAFORMAS = [("PedraMovel1", 142, 9, (0, 3)), ("PedraMovel2", 168, 11, (8, 0))]

# teto do covil (colunas, altura do vao) e a parede que desce dentro do poco
CAVERNA = (302, 337)
VAO_DA_CAVERNA = 6
PAREDOES = [(321, 322, 2)]
# (FundoFase.trecho_escuro; colunas) a chuva volta na arena
PENUMBRA = (296, CAVERNA[0], CAVERNA[1] + 1, 343)
ENSINA_A_MERGULHAR = False  # isso ja foi na fase anterior
SAIDA_COM_AJUDA = {}

# a sombra: (no, modo, coluna inicial, coluna final, coluna do gatilho)
SOMBRAS = [("SombraQuePassa", "passagem", 73, 86, 74), ("SombraDoAqueduto1", "ronda", 114, 156, 0),
           ("SombraDoAqueduto2", "ronda", 168, 195, 0)]
# emboscadas da travessia: (no, lago, quadros de descanso). A ultima da menos folga
EMBOSCADAS = [("Emboscada1", "Travessia1", 110), ("Emboscada2", "Travessia2", 80), ("Emboscada3", "Travessia3", 55)]


def linha(altura):
    """Linha (tile) do bloco de topo de um chao com essa altura."""
    return BASE - altura


def pe(altura):
    """y (px) do pe de quem esta em cima de um chao com essa altura."""
    return linha(altura) * T


def altura_em(coluna):
    """Altura do chao na coluna (sem as pedras do aqueduto nem os tabuleiros)."""
    return next(altura for c0, c1, altura in CHAO if c0 <= coluna <= c1)
