"""Relevo do Brejo (brejo_longo.py): chao, lagos, mangues, passarelas e a caverna do canal.

Alturas em blocos ACIMA DA LINHA D'AGUA (altura 0 = chao rente a ela, linha BASE); negativo = fundo de
lago. O pulo simples sobe 1 bloco e o duplo 3, tambem saindo da agua."""

T = 16
COLS = 420   # 6720 px (eram 1952): proposta aprovada em 2026-12-21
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
    # --- 3. ALDEIA DE PALAFITAS
    (191, 235, -5),
    (236, 239, 7), (240, 243, 4),    # morro que fecha o lago: so se passa por cima
    (244, 250, 1),     # cais da caixa
    (251, 258, -5),
    (259, 265, 4), (266, 268, 2),    # barranco: checkpoint 4
    (269, 299, -5),
    # --- 4. CANAL ESCURO
    (300, 318, 0),     # boca da caverna: checkpoint 5
    (319, 364, -7),
    (365, 372, 1),     # ilha: checkpoint 6
    (373, 404, -7),
    (405, COLS - 1, 0),
]
# lajes de 1 bloco (coluna inicial, coluna final, altura do topo). Na altura 0 ela boia: passa-se por baixo
LAJES = [
    (20, 22, 2),
    (124, 125, 0),                                      # flor entre os dois mangues
    (147, 149, 2), (151, 153, 5), (155, 172, 7),        # por cima dos tres mangues
    (174, 176, 4), (178, 179, 2),
    (160, 161, 0),                                      # flor do caminho de baixo
    (340, 341, 0),                                      # flor do canal
]
# (no, coluna inicial, coluna final): a agua vai da altura 0 ao fundo do lago
LAGOS = [
    ("LagoRaso", 14, 27), ("LagoDosTroncos", 36, 53), ("LagoDoJacare", 61, 78), ("LagoDoMangue", 91, 106),
    ("LagoDosDoisMangues", 115, 134), ("LagoDasRaizes", 143, 180), ("LagoDaAldeia", 191, 235),
    ("LagoDaCaixa", 251, 258), ("LagoDosTelhados", 269, 299), ("Canal1", 319, 364), ("Canal2", 373, 404),
]
CEU = 0  # blocos de tronco: 0 = ate o teto da sala
# (no, coluna, blocos afundados, blocos de tronco acima da agua ou CEU). 2 colunas cada
MANGUES = [
    ("RaizesMangue1", 98, 1, CEU),
    ("RaizesMangue2", 120, 2, CEU), ("RaizesMangue3", 128, 2, CEU),
    ("RaizesMangue4", 155, 3, 6), ("RaizesMangue5", 164, 3, 6), ("RaizesMangue6", 171, 3, 6),
]
# (no, coluna, blocos de largura)
TRONCOS = [("Tronco1", 40, 3), ("Tronco2", 47, 3), ("Tronco3", 65, 2), ("Tronco4", 71, 2), ("Tronco5", 358, 2)]
# (no, coluna, largura, altura do topo, estilo)
PASSARELAS = [
    ("PassarelaA", 194, 10, 3, "tabuas"), ("PassarelaB", 214, 10, 3, "tabuas"), ("PassarelaC", 230, 6, 7, "tabuas"),
    ("Telhado1", 259, 5, 7, "telhado"), ("PassarelaD", 266, 3, 6, "tabuas"),
    ("PassarelaE", 272, 5, 6, "tabuas"), ("PassarelaF", 282, 9, 5, "tabuas"),
]
# tabuas podres de 2 blocos: (no, coluna, altura do topo, material)
QUE_CAEM = [("TabuaPodre1", 206, 3, "madeira"), ("TabuaPodre2", 210, 3, "madeira"), ("TabuaPodre3", 226, 5, "madeira"),
            ("TabuaPodre4", 279, 6, "madeira"), ("TabuaPodre5", 293, 3, "madeira"), ("TabuaPodre6", 297, 2, "madeira")]

# caverna do canal: teto de lama (colunas, altura do vao) e as paredes que descem dentro da agua
CAVERNA = (315, 408)
VAO_DA_CAVERNA = 5
# (coluna inicial, coluna final, blocos afundados)
PAREDOES = [(325, 326, 2), (333, 336, 2), (344, 346, 3), (379, 380, 3), (387, 389, 3)]
# penumbra (FundoFase.trecho_escuro): comeca, inteira de, inteira ate, claro de novo (colunas)
PENUMBRA = (305, CAVERNA[0], CAVERNA[1] + 1, 418)
ENSINA_A_MERGULHAR = True  # o primeiro mergulho e curto
# beiras de lago altas demais de proposito: o que passa por elas
SAIDA_COM_AJUDA = {236: "passarelas da aldeia", 259: "caixa boiando"}


def linha(altura):
    """Linha (tile) do bloco de topo de um chao com essa altura."""
    return BASE - altura


def pe(altura):
    """y (px) do pe de quem esta em cima de um chao com essa altura."""
    return linha(altura) * T


def altura_em(coluna):
    """Altura do chao na coluna (sem lajes nem passarelas)."""
    return next(altura for c0, c1, altura in CHAO if c0 <= coluna <= c1)
