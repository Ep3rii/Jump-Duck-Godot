"""Tabelas do brejo_fases.py: medidas do pulo, cenas e, por fase, as celulas mexidas, a
decoracao, as mecanicas, as guardas de caixa e os textos."""
T = 16

DEC = "res://scenes/decoracao.tscn"
RAIZES = "res://scenes/raizes_mangue.tscn"
TRONCO = "res://scenes/tronco_boiando.tscn"

# tipos de decoracao.gd
JUNCO, ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, VITORIA = 6, 17, 18, 19, 20, 21, 22
NEVOA = 23  # faixa de nevoa (tiles_w blocos; origem no meio da faixa)
# vitoria-regia na frente da agua (no Agua: z -480) e do pato (-500), atras do tronco (-475)
Z_VITORIA = -476

# pedido 2026-12-13: sem flores no fundo d'agua (as do fundo dos lagos sairam)
F3_SEM_FLORES = ["Flor1", "Flor2", "Flor3"]

# ---------------------------------------------------------------- fase 4 (fase3.tscn)
# (colunas ja na arena alargada, brejo_fases_partes/alarga_arena.py: +8 do corte na coluna 62)
F3_TIRA_CELULAS = [(x, y) for x in (36, 37) for y in range(0, 22)] + \
                  [(x, y) for x in (50, 51, 80, 81) for y in range(0, 16)] + \
                  [(x, 16) for x in list(range(55, 58)) + list(range(60, 62)) + list(range(70, 72))
                   + list(range(74, 77))]
F3_DECOR = [
    ("ArvoreMorta1", ARVORE_MORTA, 48, {}),
    ("Taboa1", TABOA, 160, {}),
    ("VitoriaRegia1", VITORIA, 232, {"agua": True}),
    ("Taboa2", TABOA, 416, {}),
    ("Cogumelos1", COGUMELOS, 448, {}),
    ("VitoriaRegia2", VITORIA, 512, {"agua": True}),
    ("Toco1", TOCO, 776, {}),
    ("JuncoBarrancoEntrada", JUNCO, 808, {}),
    ("VitoriaRegia3", VITORIA, 1264, {"agua": True}),
    ("JuncoBarrancoSaida", JUNCO, 1304, {}),
    ("Taboa3", TABOA, 1328, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 1392, {}),
    ("Cogumelos2", COGUMELOS, 1428, {}),
    ("Mangue1", MANGUE, 1456, {"tiles_h": 3}),
    # nevoa baixa ate a borda: emenda com a do comeco da fase4 (fases_torre_partes.corredor_do_rei,
    # faixas em y = chao - 10 e chao - 22 a partir de x 0), que comeca na beira do brejo
    ("NevoaSaida1", NEVOA, 1552, {"tiles_w": 11, "dy": -10}),
    ("NevoaSaida2", NEVOA, 1584, {"tiles_w": 9, "dy": -22}),
]
F3_MECANICAS = [
    ("RaizesMangue1", "raizes", 576, 304, {"altura_tiles": 19, "fundo_px": 48}),
    # troncos da arena (pedido 2026-12-13: menores, 2 blocos), cinco num lago de 480 px, com 48 px
    # de agua entre eles (um pulo simples); o vao da saida fica aberto
    ("TroncoArena1", "tronco", 864, 304, {"tiles_w": 2}),
    ("TroncoArena2", "tronco", 944, 304, {"tiles_w": 2, "fase": 0.35}),
    ("TroncoArena3", "tronco", 1024, 304, {"tiles_w": 2, "fase": 0.7}),
    ("TroncoArena4", "tronco", 1104, 304, {"tiles_w": 2, "fase": 0.15}),
    ("TroncoArena5", "tronco", 1184, 304, {"tiles_w": 2, "fase": 0.55}),
]
F3_JACARE = (1056, 330)  # o chefe comeca submerso no meio da arena
F3_DICA = "DIZEM QUE UM JACARÉ|GIGANTE GUARDA O BREJO"
