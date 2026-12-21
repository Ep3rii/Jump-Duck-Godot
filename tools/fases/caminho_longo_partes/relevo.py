"""Relevo do Caminho (caminho_longo.py): tamanho, chao, lajes soltas, lagos e plataformas moveis.

As alturas sao em blocos ACIMA DO CHAO BASE (altura 0 = linha BASE), para o ritmo da fase se ler na
tabela. O pulo simples sobe 1 bloco e o duplo 3; queda de ate 4 blocos nao machuca nem pulando."""

T = 16
COLS = 440           # 7040 px (eram 2400: alvo de 5 minutos na primeira jogada, pedido 2026-12-21)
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
    # --- 2. BOSQUE: subida; caminho alto (flores) e baixo (raposa)
    (96, 109, 0),
    (110, 115, 2),
    (116, 121, 4),
    (122, 136, 1),     # vale da raposa 4
    (137, 149, -2),    # fundo do laguinho debaixo da subida (cair ali nao machuca)
    (150, 163, 12),    # alto do penhasco: checkpoint 2
    (164, 165, 10),
    (166, 173, 8),     # clareira: raposa 5
    (174, 176, 10),
    (177, 195, 8),     # raposa 6
    (196, 197, 10),
    (198, 209, 12),    # caixa 1
    (210, 213, 16),    # muro de 4 (caixa + pulo duplo)
    (214, 215, 13),
    (216, 217, 10),
    (218, 231, 8),     # beira do vao: checkpoint 3
    # --- 3. PONTE QUEBRADA: vao sem fundo, pilares e plataformas que andam
    (248, 254, 8),     # pilar 1: raposa 7
    (261, 264, 12),    # pilar 2, o ponto mais alto: flor
    (284, 290, 9),     # pilar 3: checkpoint 4
    (312, 327, 9),     # do outro lado
    # --- 4. BEIRA DO BREJO: descida, duas caixas empilhadas, cobras e lagoa
    (328, 331, 7),
    (332, 335, 5),
    (336, 339, 3),
    (340, 369, 2),     # caixas 2 e 3, cobra 1
    (370, 377, 7),     # muro de 5 (duas caixas + pulo duplo)
    (378, 381, 5),
    (382, 385, 3),
    (386, 389, 1),
    (390, 397, -2),    # lagoa do brejo
    (398, 415, 1),     # cobra 2
    (416, 419, 3),     # lombada: a pena fica atras dela
    (420, COLS - 1, 1),
]
# lajes soltas de 1 bloco (coluna inicial, coluna final, altura do topo)
LAJES = [
    # atalho da estrada (nunca em cima de um buraco: quem pula por baixo bateria a cabeca e cairia)
    (50, 53, 4), (56, 59, 4), (66, 70, 5),
    (124, 127, 5), (130, 133, 5),                           # caminho alto do vale
    (144, 147, 3), (138, 141, 6), (144, 147, 9),            # subida em ziguezague sobre o laguinho
    (169, 172, 12), (178, 181, 12), (187, 190, 12),         # copas da clareira
    (232, 234, 8),                                          # o que sobrou da ponte
    (280, 281, 11),
]
# (no, coluna inicial, coluna final, altura da superficie, estilo)
LAGOS = [
    ("LagoDoBosque", 137, 149, 1, "lago"),
    ("LagoaDoBrejo", 390, 397, 1, "brejo"),
]
# plataformas moveis de 3 blocos: (no, coluna, altura do topo, desloca em blocos (x, para cima), tema)
UMIDA_EM_DIANTE = 3  # plataforma.gd tema: tileset do brejo, que combina com o chao umido
PLATAFORMAS = [
    ("Ponte1", 236, 8, (7, 0), UMIDA_EM_DIANTE),
    ("Ponte2", 256, 8, (0, 4), UMIDA_EM_DIANTE),
    ("Ponte3", 266, 12, (9, 0), UMIDA_EM_DIANTE),
    # as duas se cruzam no meio do ultimo vao: e preciso trocar de uma para a outra
    ("Ponte4", 292, 9, (5, 0), UMIDA_EM_DIANTE),
    ("Ponte5", 308, 9, (-5, 0), UMIDA_EM_DIANTE),
]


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
