"""Tabelas do brejo_fases.py: medidas do pulo, cenas e, por fase, as celulas mexidas, a
decoracao, as mecanicas, as guardas de caixa e os textos."""
from alcance_pulo_partes.medidas import altura_dupla, altura_simples


T = 16
QUEDA_DANO = 96   # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT
# pulo do pato (spd_pulo -3.75, pedido 2026-11-28d; tools/fases/alcance_pulo.py)
PULO_APICE = int(altura_simples())     # 30 px: o simples sobe 1 bloco
PULO_DUPLO = int(altura_dupla()[0])    # 60 px: o duplo sobe 3 blocos (4 = 64 nao)
PULO_DUPLO_MAX = PULO_DUPLO
CAIXA = 16

DEC = "res://scenes/decoracao.tscn"
RAIZES = "res://scenes/raizes_mangue.tscn"
TRONCO = "res://scenes/tronco_boiando.tscn"

# tipos de decoracao.gd
JUNCO, ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, VITORIA = 6, 17, 18, 19, 20, 21, 22
NEVOA = 23  # faixa de nevoa (tiles_w blocos; origem no meio da faixa)
# vitoria-regia na frente da agua (no Agua: z -480) e do pato (-500), atras do tronco (-475)
Z_VITORIA = -476

# ---------------------------------------------------------------- fase 2 (fase1.tscn)
# muro de 4 (topo y=160; era 5, topo 144, com o pulo antigo) e degrau de 3 do outro lado (y=176), longe do bloco solto da Flor2
# (coluna 47, topo y=176): de cima dele o pulo duplo alcanca ~100 px, e o muro fica a 144
# descida do lado de la do muro: andando, o pato passa direto por um degrau de 1 bloco (cai 16 px
# em ~11 quadros e anda 22 px), entao as quedas se somam (do topo do muro ao chao baixo daria 128
# px). Patamar de 3 blocos em y=208 (colunas 60..62): do muro ele cai no patamar e do patamar no
# chao baixo (64 px cada), sem dano.
F1_DESCIDA = [(60, 13)] + [(x, y) for x in (61, 62) for y in range(13, 17)]
# pulo de 30 px (pedido 2026-11-28d): o muro baixou para 4 blocos acima do planalto (topo y=160):
# sem caixa faltam 64 px (o duplo vai a 60), de cima da caixa 48
F1_MURO = [(57, y) for y in range(10, 14)] + [(58, y) for y in range(10, 14)] + \
          [(59, y) for y in range(11, 14)] + F1_DESCIDA
# Outros ajustes do pulo novo (celulas fixas: rodar de novo nao muda nada):
#  - o chao entre o ressalto e o paredao do comeco (colunas 34-39) subiu 1 bloco (vira um
#    ressalto so, ate o paredao): a caixa 1 empurrada ate o paredao fica 16 px mais alta e de
#    cima dela faltam 48 px (antes, da caixa no chao, faltavam 64, hoje impossivel); do ressalto
#    sem a caixa faltam 64;
#  - o alto depois do patamar da raposa 2 (colunas 75-90) baixou 1 bloco (topo y=208): do
#    patamar (y=256) faltam 48 px; do chao baixo (272) faltam 64 (continua sem dar);
#  - (57|58, 9): a linha de cima do muro antigo.
F1_RESSALTO = [(x, 18) for x in range(34, 40)]
F1_TIRA_CEL = [(57, 9), (58, 9)] + [(x, 12) for x in range(75, 91)]
# objetos que acompanham o chao novo (no, x, y)
F1_POSICOES = [("Cenoura1", 592, 288), ("Flor3", 1304, 208), ("Arvore3", 1376, 208)]
F1_TIRA = ["Porta1", "Placa1", "Arbusto3", "Cerca2"]
# (no, tipo, x, extras); o y e o topo do chao na coluna de x
F1_DECOR = [
    ("Junco1", JUNCO, 1144, {}),
    ("Junco2", JUNCO, 1256, {}),
    ("Toco1", TOCO, 1632, {}),  # (1616 ficava na quina da plataforma, meio no vazio)
    ("Taboa1", TABOA, 1712, {}),
    ("Cogumelos1", COGUMELOS, 1768, {}),
    ("ArvoreMorta1", ARVORE_MORTA, 1880, {}),
    ("Taboa2", TABOA, 1952, {}),
    ("Toco2", TOCO, 2008, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 2136, {}),
    ("Cogumelos2", COGUMELOS, 2200, {}),
    ("Taboa3", TABOA, 2232, {}),
    ("Mangue1", MANGUE, 2344, {"tiles_h": 3}),
]
F1_CAIXA2 = (872, 224)  # no planalto, 2 blocos antes do muro
# Guardas de caixa (scripts/objetos/guarda_caixas.gd). A caixa arremessada no pulo duplo voa ~13 px
# acima do que o pato sobe de cima dela, entao todo degrau que se sobe com caixa + pulo duplo
# tambem deixa a caixa parar la em cima (ou do outro lado), onde o pato nao chega. A guarda
# devolve a caixa ao inicio quando ela fica parada fora de 'alcance' e o pato esta em 'lado'.
# (no, caixas, alcance (x, y, w, h), lado (x, y, w, h))
GUARDA = "res://scripts/objetos/guarda_caixas.gd"
F1_GUARDAS = [
    # paredao do comeco (coluna 40, planalto em y=224): a Caixa1 serve no chao baixo (x < 633)
    ("GuardaCaixa1", ["Caixa1"], (0, 240, 633, 200), (0, 200, 640, 200)),
    # muro (colunas 57-58, topo 144): a Caixa2 serve no planalto antes dele (x 640..904)
    ("GuardaCaixa2", ["Caixa2"], (640, 0, 265, 232), (640, 0, 272, 232)),
]
F1_ARVORE2 = (984, 272)  # a arvore do planalto saiu de tras do muro
F1_VACA = ["MUUU... DAQUI PARA A FRENTE|O CHÃO VIRA BREJO", "CUIDE-SE NA LAMA,|PATO. MUUU!"]

# ---------------------------------------------------------------- fase 3 (fase2.tscn)
F2_COLUNA = [(x, y) for x in (68, 69) for y in range(0, 22)]
F2_DECOR = [
    ("ArvoreMorta1", ARVORE_MORTA, 40, {}),
    ("Taboa1", TABOA, 184, {}),
    ("VitoriaRegia1", VITORIA, 264, {"agua": True}),
    ("Junco1", JUNCO, 456, {}),
    ("Taboa2", TABOA, 476, {}),
    ("Cogumelos1", COGUMELOS, 516, {}),
    ("VitoriaRegia2", VITORIA, 720, {"agua": True}),
    ("Toco1", TOCO, 828, {}),
    ("ArvoreMorta2", ARVORE_MORTA, 900, {}),
    ("VitoriaRegia3", VITORIA, 1168, {"agua": True}),
    ("Taboa3", TABOA, 1312, {}),
    ("Toco2", TOCO, 1440, {}),
    ("ArvoreMorta3", ARVORE_MORTA, 1580, {}),
    ("Cogumelos2", COGUMELOS, 1640, {}),
    ("Taboa4", TABOA, 1704, {}),
    ("Mangue1", MANGUE, 1776, {"tiles_h": 3}),
    ("Taboa5", TABOA, 1880, {}),
    ("Junco2", JUNCO, 1920, {}),
]
# (no, cena, x, y, propriedades)
F2_MECANICAS = [
    ("RaizesMangue1", "raizes", 1088, 304, {"altura_tiles": 19, "fundo_px": 48}),
    ("Tronco1", "tronco", 368, 304, {"tiles_w": 3}),
    ("Tronco2", "tronco", 960, 304, {"tiles_w": 3, "fase": 0.4}),
]
# pedido 2026-12-13: sem flores no fundo d'agua (as do fundo dos lagos sairam)
F2_SEM_FLORES = ["Flor1", "Flor3"]
F3_SEM_FLORES = ["Flor1", "Flor2", "Flor3"]
# o sapo-dica no lugar da placa (pedido 2026-12-13): onde a Dica1 ficava e o que ele diz
F2_SAPO = (120, 304)
F2_SAPO_FALAS = ["CROAC! A ÁGUA DO BREJO|É TURVA...", "CUIDADO COM OS JACARÉS!|NO FUNDO ELES NÃO APARECEM."]
ANIMAL = "res://scenes/animal.tscn"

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
# a cobra (ideias extras de 2026-12-13) no lugar da Raposa3, no chao da beira do brejo
F1_COBRA = ("Raposa3", (1904, 256))
COBRA = "res://scenes/cobra.tscn"
