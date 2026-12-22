"""Relevo do Caminho (caminho_longo.py): tamanho, chao, lajes soltas, lagos e plataformas moveis.

As alturas sao em blocos ACIMA DO CHAO BASE (altura 0 = linha BASE), para o ritmo da fase se ler na
tabela. O pulo simples sobe 1 bloco e o duplo 3; queda de ate 4 blocos nao machuca nem pulando."""

T = 16
COLS = 606           # 9696 px (eram 7040): 5 minutos na primeira jogada em todas as fases (2026-12-21)
ROWS = 36            # 576 px: o bosque e a ponte sobem; a base fica a 48 px do fundo, como nas vizinhas
BASE = 33            # linha do topo do chao de altura 0

# (coluna inicial, coluna final, altura); colunas que faltam = buraco sem fundo
CHAO = [
    # --- 1. ESTRADA: corrida leve, raposas e um atalho por cima
    (0, 19, 0),
    (23, 34, 0),       # raposa 1 entre dois buracos
    (38, 45, 0),
    (46, 47, 2),       # degrau para o atalho das lajes
    (48, 60, 0),       # raposa 2
    (65, 78, 1),       # raposa 3
    (82, 95, 0),       # checkpoint 1
    (96, 98, 2),
    (99, 110, 4),      # no alto da ladeira: a carroca
    (111, 114, 3),
    (115, 118, 2),
    (119, 131, 1),     # raposa 6, no caminho da carroca
    (132, 141, -2),    # vala: larga demais para pular; a carroca vira degrau encostada do outro lado
    (142, 147, 3),
    (148, 150, 1),
    # --- 2. BOSQUE: subida; caminho alto (flores) e baixo (raposa)
    (151, 164, 0),
    (165, 170, 2),
    (171, 176, 4),
    (177, 191, 1),     # vale da raposa 4
    (192, 204, -2),    # fundo do laguinho debaixo da subida (cair ali nao machuca)
    (205, 218, 12),    # alto do penhasco: checkpoint 2
    (219, 220, 10),
    (221, 228, 8),     # clareira: raposa 5
    (229, 231, 10),
    (232, 250, 8),
    (251, 256, 9),     # boca da toca: checkpoint
    # toca das raposas em ziguezague (tres andares): aqui so o chao do de baixo, os outros sao lajes
    (257, 265, 1),
    (266, 267, 2),
    (268, 281, 1),     # raposa da toca, e logo depois um buraco
    (285, 291, 1),
    (292, 299, 1),     # dentro da arvore oca
    (300, 311, 12),    # caixa 1
    (312, 315, 16),    # muro de 4 (caixa + pulo duplo)
    (316, 317, 13),
    (318, 319, 10),
    (320, 333, 8),     # beira do vao: checkpoint 3
    # --- 3. PONTE QUEBRADA: vao sem fundo, pilares e plataformas que andam
    (350, 356, 8),     # pilar 1: raposa 7
    (363, 366, 12),    # pilar 2, o ponto mais alto: flor
    (386, 392, 9),     # pilar 3: checkpoint 4
    (414, 420, 9),     # checkpoint 5: dali saem as tabuas que balancam
    (447, 457, 9),     # do outro lado: checkpoint da ponte
    # --- 4. BEIRA DO BREJO: descida, duas caixas empilhadas, cobras e lagoa
    (458, 461, 7),
    (462, 465, 5),
    (466, 469, 3),
    (470, 499, 2),     # caixas 2 e 3, cobra 1
    (500, 507, 7),     # muro de 5 (duas caixas + pulo duplo)
    (508, 511, 5),
    (512, 515, 3),
    (516, 519, 1),
    (520, 527, -2),    # lagoa do brejo
    (528, 533, 1),
    (534, 541, 0),     # lama funda
    (542, 548, 1),     # cobra 3
    (549, 557, 0),
    (558, 561, 2),
    (562, 569, 0),
    (570, 581, 1),     # cobra 2
    (582, 585, 3),     # lombada: a pena fica atras dela
    (586, COLS - 1, 1),
]
# lajes soltas de 1 bloco (coluna inicial, coluna final, altura do topo)
LAJES = [
    # atalho da estrada (nunca em cima de um buraco: quem pula por baixo bateria a cabeca e cairia)
    (50, 53, 4), (56, 59, 4), (66, 70, 5),
    (179, 182, 5), (185, 188, 5),                           # caminho alto do vale
    (199, 202, 3), (193, 196, 6), (199, 202, 9),            # subida em ziguezague sobre o laguinho
    (224, 227, 12), (233, 236, 12), (242, 245, 12),         # copas da clareira
    (334, 336, 8),                                          # o que sobrou da ponte
    (382, 383, 11),
    (123, 126, 6),                                          # flor da ladeira: so de cima da carroca
    (257, 285, 9), (266, 267, 10),                          # andar de cima da toca: vai para a direita
    (261, 289, 5), (272, 273, 6),                           # andar do meio: volta para a esquerda
]
# (no, coluna inicial, coluna final, altura da superficie, estilo)
LAGOS = [
    ("LagoDoBosque", 192, 204, 1, "lago"),
    ("LagoaDoBrejo", 520, 527, 1, "brejo"),
]
# plataformas moveis de 3 blocos: (no, coluna, altura do topo, desloca em blocos (x, para cima), tema)
UMIDA_EM_DIANTE = 3  # plataforma.gd tema: tileset do brejo, que combina com o chao umido
PLATAFORMAS = [
    ("Ponte1", 338, 8, (7, 0), UMIDA_EM_DIANTE),
    ("Ponte2", 358, 8, (0, 4), UMIDA_EM_DIANTE),
    ("Ponte3", 368, 12, (9, 0), UMIDA_EM_DIANTE),
    # as duas se cruzam no meio do ultimo vao: e preciso trocar de uma para a outra
    ("Ponte4", 394, 9, (5, 0), UMIDA_EM_DIANTE),
    ("Ponte5", 410, 9, (-5, 0), UMIDA_EM_DIANTE),
]
# a carroca (carroca.gd): coluna; ela desce a ladeira e para encostada no fim da vala
CARROCA = 104
# toca das raposas: o teto (colunas, altura de baixo e de cima, inclusas), a parede que separa os dois andares
# de cima da arvore oca, o nicho da flor cavado embaixo da boca, os buracos de 1 bloco do teto por onde
# entra o sol (coluna, blocos que o facho desce) e a arvore oca da saida
MORRO = (257, 291, 14, 18)
DIVISORIA = (290, 291, 5, 13)
NICHO = (253, 256, 2, 4)
FRESTAS = [(262, 4), (276, 4), (288, 8)]
ARVORE_OCA = (292, 299, 1)  # colunas do oco e altura do chao dele
PRATELEIRAS = [("Prateleira1", 297, 3, 4), ("Prateleira2", 292, 3, 7), ("Prateleira3", 297, 3, 10)]
SAIDA_DA_ARVORE = 12  # altura
RAIZES = [(259, 13), (265, 13), (270, 13), (280, 13), (285, 13), (263, 8), (270, 8), (278, 8), (283, 8),
          (264, 4), (271, 4), (279, 4), (287, 4)]
# tabuas da ponte que balancam (lustre.gd): (no, x do meio em px, fase do balanco)
BALANCOS = [("Balanco1", 6828, 0.0), ("Balanco2", 6944, 0.5), ("Balanco3", 7060, 0.0)]
CABO = (420, 27, 9, 9)  # coluna do poste, vao, altura do chao, blocos do chao ate o cabo
LAMAS = [("Lama1", 534, 541), ("Lama2", 549, 557), ("Lama3", 562, 569)]


def linha(altura):
    """Linha (tile) do bloco de topo de um chao com essa altura."""
    return BASE - altura


def pe(altura):
    """y (px) do pe de quem esta em cima de um chao com essa altura."""
    return linha(altura) * T


def altura_em(coluna):
    """Altura do chao na coluna (sem as lajes), ou None no buraco."""
    for c0, c1, altura in CHAO:
        if c0 <= coluna <= c1:
            return altura
    return None
