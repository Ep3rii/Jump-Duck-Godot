"""Relevo do Jacare Gigante (jacare_longo.py): chao, lagos, aqueduto, travessia, covil e arena.

Alturas em blocos ACIMA DA LINHA D'AGUA (altura 0 = chao rente a ela, linha BASE); negativo = fundo de
lago. BASE, a fundura dos lagos e o desenho da arena sao os da arena de sempre: a luta nao mudou, so andou
ARENA_ANDOU colunas para a direita (propostas aprovadas em 2026-12-21)."""

T = 16
COLS = 580   # 9280 px (eram 6400, e 1728 antes); multiplo de 4, pela emenda com a fase 5
ROWS = 26
BASE = 19
ARENA_ANDOU = 472

# (coluna inicial, coluna final, altura)
CHAO = [
    # --- 1. TERRITORIO: rastros, jacares comuns, a sombra que passa e os dois lagos em que ela caca
    (0, 15, 0), (16, 27, -4), (28, 33, 1), (34, 36, 3), (37, 44, 1),
    (45, 60, -5), (61, 70, 0),
    (71, 88, -5),                       # a sombra atravessa este lago uma vez
    (89, 96, 0), (97, 136, -5),         # daqui em diante ela procura o pato: so os juncos escondem
    (137, 142, 0), (143, 182, -5), (183, 190, 1),
    # --- 2. AQUEDUTO em dois niveis (as pedras ficam em PEDRAS)
    (191, 195, 3), (196, 260, -5), (261, 264, -5), (265, 299, -5), (300, 305, 3),
    # --- 3. TRAVESSIA: quatro lagos so com troncos; as ilhas sao seguras
    (306, 313, 0), (314, 338, -5), (339, 344, 1), (345, 368, -5), (369, 373, 1), (374, 397, -5),
    (398, 411, 1), (412, 426, -5),      # o ultimo, fechado pela estacada: a margem segura fica a um pulo dela
    # --- 4. COVIL: dois pocos e, entre eles, o morro com a galeria de cima
    (427, 441, 0), (442, 446, 2), (447, 457, -4), (458, 466, 0),
    (467, 469, 3), (470, 472, 6), (473, 482, 9), (483, 485, 6), (486, 488, 3), (489, 493, 0),
    (494, 504, -4), (505, 522, 0),
    # --- ARENA (o mesmo desenho de antes)
    (523, 552, -5),
    (553, COLS - 1, 0),
]
LAJES = []
# prateleiras de lama soltas no ar, 1 bloco de grossura: (coluna inicial, coluna final, altura)
PRATELEIRAS = [(454, 468, 9)]
# pedra do aqueduto, no tileset da torre: (coluna inicial, coluna final, altura do topo, altura da base)
PEDRAS = [
    (191, 195, 3, -6),
    (259, 260, 8, 7),                   # meio caminho da descida ao nivel de baixo
    (261, 264, 16, -6),                 # a torre partida: so se passa por cima, com a caixa
    (265, 267, 13, 10),
    (300, 305, 3, -6),
]
LAGOS = [
    ("LagoDosRastros", 16, 27), ("LagoDosJacares", 45, 60), ("LagoDaSombra", 71, 88),
    ("LagoDaCaca1", 97, 136), ("LagoDaCaca2", 143, 182),
    ("LagoDoAqueduto1", 196, 260), ("LagoDoAqueduto2", 265, 299),
    ("Travessia1", 314, 338), ("Travessia2", 345, 368), ("Travessia3", 374, 397), ("Travessia4", 412, 426),
    ("PocoDoCovil", 447, 457), ("PocoDoCovil2", 494, 504), ("Arena", 523, 552),
]
MANGUES = [("RaizesMangue1", 52, 2, 0)]
# (no, coluna, blocos de largura[, defasagem do balanco])
TRONCOS = [
    ("Tronco1", 20, 3), ("Tronco2", 47, 2), ("Tronco3", 57, 2),
    ("Tronco4", 73, 3), ("Tronco5", 79, 3), ("Tronco6", 85, 2),
    # travessia: 3 blocos de agua entre eles (um pulo simples), como na arena
    ("Travessia1a", 316, 2), ("Travessia1b", 321, 2, 0.3), ("Travessia1c", 326, 2, 0.6), ("Travessia1d", 331, 2, 0.1),
    ("Travessia1e", 336, 2, 0.5),
    ("Travessia2a", 347, 2), ("Travessia2b", 352, 2, 0.4), ("Travessia2c", 357, 2, 0.8), ("Travessia2d", 362, 2, 0.2),
    ("Travessia2e", 366, 2, 0.6),
    ("Travessia3a", 376, 2), ("Travessia3b", 381, 2, 0.35), ("Travessia3c", 386, 2, 0.7), ("Travessia3d", 391, 2, 0.15),
    ("Travessia3e", 395, 2, 0.5),
    # o 4a encosta na estacada: a bocada nele a alcanca
    ("Travessia4a", 416, 2, 0.8), ("Travessia4b", 421, 2, 0.2),
    ("TroncoArena1", 54 + ARENA_ANDOU, 2), ("TroncoArena2", 59 + ARENA_ANDOU, 2, 0.35),
    ("TroncoArena3", 64 + ARENA_ANDOU, 2, 0.7), ("TroncoArena4", 69 + ARENA_ANDOU, 2, 0.15),
    ("TroncoArena5", 74 + ARENA_ANDOU, 2, 0.55),
]
# tabuleiros com arcos (largura 4k + 1): (no, coluna, largura, altura do topo, estilo)
PASSARELAS = [
    ("Arcos1", 197, 9, 6, "aqueduto"), ("Arcos2", 217, 9, 9, "aqueduto"), ("Arcos3", 233, 5, 12, "aqueduto"),
    ("ArcosAltos", 241, 17, 12, "aqueduto"), ("ArcosBaixos", 241, 17, 4, "aqueduto"), ("Arcos4", 281, 9, 9, "aqueduto"),
]
# pedras soltas de 2 blocos: (no, coluna, altura do topo, material)
QUE_CAEM = [("PedraSolta1", 208, 7, "pedra"), ("PedraSolta2", 212, 8, "pedra"), ("PedraSolta3", 292, 7, "pedra"),
            ("PedraSolta4", 296, 5, "pedra")]
# plataformas moveis de 3 blocos: (no, coluna, altura do topo, desloca em blocos (x, para cima), espera).
# O elevador leva a caixa do nivel de baixo ao de cima: espera mais, para dar tempo de por e tirar
PLATAFORMAS = [("PedraMovel1", 228, 9, (0, 3), 40), ("Elevador", 238, 4, (0, 8), 120), ("PedraMovel2", 269, 11, (8, 0), 40)]

# teto do covil (colunas, altura do vao) e as paredes que descem dentro dos pocos
CAVERNA = (432, 517)
VAO_DA_CAVERNA = 14
PAREDOES = [(451, 452, 2), (498, 499, 2)]
# (FundoFase.trecho_escuro; colunas) a chuva volta na arena
PENUMBRA = (426, CAVERNA[0], CAVERNA[1] + 1, 523)
ENSINA_A_MERGULHAR = False  # isso ja foi na fase anterior
SAIDA_COM_AJUDA = {}

# a sombra: (no, modo, coluna inicial, coluna final, coluna do gatilho)
SOMBRAS = [("SombraQuePassa", "passagem", 73, 86, 74), ("SombraDoAqueduto1", "ronda", 200, 256, 0),
           ("SombraDoAqueduto2", "ronda", 269, 296, 0)]
# a cacada do territorio: (no, lago, quadros de descanso) e as moitas que escondem (no, coluna, largura)
CACADAS = [("Cacada1", "LagoDaCaca1", 90), ("Cacada2", "LagoDaCaca2", 60)]
MOITAS = [("Moita1", 104, 4), ("Moita2", 115, 4), ("Moita3", 126, 4), ("Moita4", 150, 3), ("Moita5", 161, 3), ("Moita6", 172, 3)]
# emboscadas da travessia: (no, lago, quadros de descanso). A ultima da menos folga
EMBOSCADAS = [("Emboscada1", "Travessia1", 110), ("Emboscada2", "Travessia2", 80), ("Emboscada3", "Travessia3", 55),
              ("Emboscada4", "Travessia4", 80)]
# (no, coluna, blocos acima da agua): desce ate o fundo do lago
ESTACADA = ("Estacada", 418, 5)
# jacares comuns dormindo no covil: (no, coluna, altura)
DORMINDO = [("Dorminhoco1", 437, 0), ("Dorminhoco2", 462, 0), ("Dorminhoco3", 478, 9)]


def linha(altura):
    """Linha (tile) do bloco de topo de um chao com essa altura."""
    return BASE - altura


def pe(altura):
    """y (px) do pe de quem esta em cima de um chao com essa altura."""
    return linha(altura) * T


def altura_em(coluna):
    """Altura do chao na coluna (sem as pedras do aqueduto nem os tabuleiros)."""
    return next(altura for c0, c1, altura in CHAO if c0 <= coluna <= c1)
