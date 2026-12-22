"""Relevo do Brejo (brejo_longo.py): chao, lagos, mangues, passarelas e a caverna do canal.

Alturas em blocos ACIMA DA LINHA D'AGUA (altura 0 = chao rente a ela, linha BASE); negativo = fundo de
lago. O pulo simples sobe 1 bloco e o duplo 3, tambem saindo da agua."""

T = 16
COLS = 568   # 9088 px (eram 6720, e 1952 antes): propostas aprovadas em 2026-12-21
ROWS = 36
BASE = 27    # 9 linhas abaixo dela: os lagos descem ate 7

# (coluna inicial, coluna final, altura)
CHAO = [
    # --- 1. MARGEM: aprende a nadar sem perigo; o primeiro jacare e visto do alto
    (0, 13, 0),
    (14, 27, -2),      # lago raso
    (28, 31, 0), (32, 35, 1),
    (36, 53, -4),      # troncos
    (54, 56, 0), (57, 60, 2),   # mirante: checkpoint 1
    (61, 78, -5),      # jacare 1
    (79, 90, 0),
    # --- 2. RAIZES DE MANGUE: mergulhos cada vez maiores
    (91, 106, -5), (107, 114, 1),    # checkpoint 2
    (115, 134, -5), (135, 142, 0),
    (143, 180, -6),    # por cima (lajes) ou por baixo (flor e jacare 2)
    (181, 186, 0), (187, 190, 1),    # checkpoint 3
    # os tuneis do mangue: um folego so nao basta, vai-se de bolha em bolha
    (191, 201, -7), (202, 204, -5), (205, 211, -7), (212, 214, -5), (215, 226, -7),
    (227, 234, 1),     # checkpoint 4
    # --- 3. ALDEIA DE PALAFITAS
    (235, 279, -5),
    (280, 283, 7), (284, 287, 4),    # morro que fecha o lago: so se passa por cima
    (288, 292, 1),     # cais da canoa: checkpoint 5
    (293, 342, -5),    # a casa do meio guarda a chave; o portao fica na outra margem
    (343, 350, 1),
    (351, 357, 1),     # cais da caixa
    (358, 365, -5),
    (366, 372, 4), (373, 375, 2),    # barranco: checkpoint 4
    (376, 406, -5),
    # --- 4. CANAL ESCURO
    (407, 425, 0),     # boca da caverna: checkpoint 5
    (426, 471, -7),
    (472, 479, 1),     # ilha: checkpoint 6
    (480, 511, -7),
    (512, 519, 0),     # ilha: checkpoint 9
    (520, 532, -7), (533, 535, -6), (536, 552, -7),    # o braco fundo: so com as bolhas
    (553, COLS - 1, 0),
]
# lajes de 1 bloco (coluna inicial, coluna final, altura do topo). Na altura 0 ela boia: passa-se por baixo
LAJES = [
    (20, 22, 2),
    (124, 125, 0),                                      # flor entre os dois mangues
    (147, 149, 2), (151, 153, 5), (155, 172, 7),        # por cima dos tres mangues
    (174, 176, 4), (178, 179, 2),
    (160, 161, 0),                                      # flor do caminho de baixo
    (447, 448, 0),                                      # flor do canal
    (63, 64, 5), (69, 72, 7),                           # flor por cima do lago do primeiro jacare
    # o portao da aldeia: um arco de lama grosso demais para passar por cima
    (344, 350, 5), (344, 350, 6), (344, 350, 7), (344, 350, 8), (344, 350, 9),
]
# (no, coluna inicial, coluna final): a agua vai da altura 0 ao fundo do lago
LAGOS = [
    ("LagoRaso", 14, 27), ("LagoDosTroncos", 36, 53), ("LagoDoJacare", 61, 78), ("LagoDoMangue", 91, 106),
    ("LagoDosDoisMangues", 115, 134), ("LagoDasRaizes", 143, 180), ("LagoDaAldeia", 235, 279),
    ("LagoDaCaixa", 358, 365), ("LagoDosTelhados", 376, 406), ("Canal1", 426, 471), ("Canal2", 480, 511),
    ("LagoDosTuneis", 191, 226), ("LagoDaCanoa", 293, 342), ("Canal3", 520, 552),
]
CEU = 0  # blocos de tronco: 0 = ate o teto da sala
# (no, coluna, blocos afundados, blocos de tronco acima da agua ou CEU). 2 colunas cada
MANGUES = [
    ("RaizesMangue1", 98, 1, CEU),
    ("RaizesMangue2", 120, 2, CEU), ("RaizesMangue3", 128, 2, CEU),
    ("RaizesMangue4", 155, 3, 6), ("RaizesMangue5", 164, 3, 6), ("RaizesMangue6", 171, 3, 6),
]
# (no, coluna, blocos de largura)
TRONCOS = [("Tronco1", 40, 3), ("Tronco2", 47, 3), ("Tronco3", 65, 2), ("Tronco4", 71, 2), ("Tronco5", 465, 2)]
# (no, coluna, largura, altura do topo, estilo)
PASSARELAS = [
    ("PassarelaDaCanoa", 313, 7, 3, "tabuas"), ("TelhadoDaChave", 314, 5, 6, "telhado"),
    ("PassarelaA", 238, 10, 3, "tabuas"), ("PassarelaB", 258, 10, 3, "tabuas"), ("PassarelaC", 274, 6, 7, "tabuas"),
    ("Telhado1", 366, 5, 7, "telhado"), ("PassarelaD", 373, 3, 6, "tabuas"),
    ("PassarelaE", 379, 5, 6, "tabuas"), ("PassarelaF", 389, 9, 5, "tabuas"),
]
# tabuas podres de 2 blocos: (no, coluna, altura do topo, material)
QUE_CAEM = [("TabuaDaChave", 321, 5, "madeira"),
            ("TabuaPodre1", 250, 3, "madeira"), ("TabuaPodre2", 254, 3, "madeira"), ("TabuaPodre3", 270, 5, "madeira"),
            ("TabuaPodre4", 386, 6, "madeira"), ("TabuaPodre5", 400, 3, "madeira"), ("TabuaPodre6", 404, 2, "madeira")]

# colunas de bolhas que devolvem o folego: (no, coluna, altura do pe, blocos)
BOLHAS = [("Bolhas1", 201, -7, 4), ("Bolhas2", 208, -7, 4), ("Bolhas3", 216, -7, 4),
          ("Bolhas4", 531, -7, 3), ("Bolhas5", 540, -7, 3)]
# (no, coluna do meio, lago) e a porta trancada do portao (coluna)
CANOA = ("Canoa", 296, "LagoDaCanoa")
PORTAO = 347
ARCO_DO_PORTAO = (344, 350, 4, 1)  # vao do arco: colunas, altura de cima e de baixo (lama escura ao fundo)

# caverna do canal: teto de lama (colunas, altura do vao) e as paredes que descem dentro da agua
CAVERNA = (422, 556)
VAO_DA_CAVERNA = 5
# (coluna inicial, coluna final, blocos afundados)
PAREDOES = [(432, 433, 2), (440, 443, 2), (451, 453, 3), (486, 487, 3), (494, 496, 3), (525, 546, 4)]
# morro que atravessa o lago dos tuneis: (coluna inicial, coluna final, altura do topo, blocos afundados)
MORROS = [(195, 222, 8, 3)]
# penumbra (FundoFase.trecho_escuro): comeca, inteira de, inteira ate, claro de novo (colunas)
PENUMBRA = (412, CAVERNA[0], CAVERNA[1] + 1, 566)
ENSINA_A_MERGULHAR = True  # o primeiro mergulho e curto
# beiras de lago altas demais de proposito: o que passa por elas
SAIDA_COM_AJUDA = {280: "passarelas da aldeia", 366: "caixa boiando"}


def linha(altura):
    """Linha (tile) do bloco de topo de um chao com essa altura."""
    return BASE - altura


def pe(altura):
    """y (px) do pe de quem esta em cima de um chao com essa altura."""
    return linha(altura) * T


def altura_em(coluna):
    """Altura do chao na coluna (sem lajes nem passarelas)."""
    return next(altura for c0, c1, altura in CHAO if c0 <= coluna <= c1)
