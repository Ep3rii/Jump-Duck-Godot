"""Tabelas da fase 1 longa (fase1_longa.py): tamanho, relevo, objetos, placas, animais e ext_resources."""

FASE = "tutorial"
T = 16
COLS = 212           # 3392 px (eram 5120: pedido 2026-12-21, sem trechos que repetem licao)
ROWS = 22            # 352 px, igual a antiga
COPIA_ATE = 75       # colunas 0..75 vem da cena atual
QUEDA_DANO = 96      # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT
PULO_APICE = 30      # subida do pulo simples (3,75 + 3,5 + ... + 0,25 px; alcance_pulo.py)
SOBE_DUPLO = 3       # blocos que o pulo duplo sobe encostado (60 px; 4 blocos = 64 nao)
CHEIO = (0, 1, 3, 0)  # bloco cheio de grama (o auto-tile de level.gd escolhe o desenho)
# estrada do fim (mescla_fim 'terra'): onde comeca a mistura e onde fica inteira
ESTRADA = (COLS - 18, COLS - 10)

# ---------------------------------------------------------------- relevo (colunas novas)
# (coluna inicial, coluna final, linha do topo do chao): o chao vai do topo ate a linha 21
# Pedido 2026-12-13: sem a mecanica de escalada, o cipo do penhasco virou degraus (colunas 48-49).
# Pedido 2026-12-21: a fazenda ensina pelo relevo, sem placas, e cada licao aparece uma vez. Sairam
# a beirada alta (repetia o penhasco), a laje da flor e as duas caixas empilhadas (vao para uma
# fase seguinte), uma lombada e a terceira raposa.
RELEVO = [
    # degraus do penhasco (antes: o cipo 1): 3 + 2 + 3 blocos ate o chao, de 2 colunas para o
    # pato que sai andando pousar em cada um (de 1 coluna ele passava direto e caia tudo)
    (48, 49, 14),
    (50, 51, 16),
    (76, 83, 17),     # ovelha e cerca
    (84, 91, 20),     # laguinho raso (agua nas linhas 17..19, fundo na 20)
    (92, 125, 17),    # raposa 1, flor e caixa 2
    (126, 127, 15),   # murinho de 2 (a caixa nao passa empurrada: carregue)
    (128, 135, 17),   # pouse a caixa e empurre ate o paredao
    (136, 143, 13),   # paredao de 4 (caixa + pulo duplo; sem a caixa faltam 64 px > 60)
    (144, 147, 15),
    (148, 155, 17),   # caixa 3
    (156, 167, 19),   # cercado da raposa 2 (2 abaixo)
    (168, 185, 17),   # checkpoint 2, aguia e caixa 6
    (186, 189, 14),   # lombada com flor (pulo duplo); a pena fica atras dela
    (190, COLS - 1, 17),  # fazenda do fim e estrada
]
# Ajustes do comeco copiado (pulo de 30 px, pedido 2026-11-28d): celulas tiradas das colunas
# 0..75 (idempotente: tirar de novo nao muda nada).
#  - murinho das colunas 20-21 baixou para 1 bloco (o pulo simples sobe 1 bloco, nao 2);
#  - paredao do feno (colunas 61..75) baixou para 4 blocos (linha 15): com o feno (16 px) faltam
#    48 px (o duplo vai a 60); sem o feno faltam 64.
TIRA_COPIA = [(20, 17), (21, 17)] + [(x, 14) for x in range(61, 76)]
# agua: (x, y) do canto INFERIOR esquerdo em px, largura e altura em tiles
LAGO = (84 * T, 20 * T, 8, 3)

# ---------------------------------------------------------------- objetos
# (no, x, y, propriedades extras); os ja existentes mantem o unique_id da cena atual
DECORACAO = [
    ("Moinho", 44, 304, {}),
    ("Cerca1", 200, 288, {"tipo": 2}),
    ("Repolho1", 368, 304, {"tipo": 10, "tiles_w": 2}),
    ("Espantalho1", 512, 256, {"tipo": 12, "tiles_w": 1}),
    ("Arvore1", 616, 192, {"tipo": 3}),
    ("Arbusto1", 920, 304, {"tipo": 4}),
    ("Cenoura1", 952, 304, {"tipo": 11, "tiles_w": 1}),
    ("Arvore2", 1112, 240, {"tipo": 3}),
    ("Cerca2", 1216, 272, {"tipo": 2, "tiles_w": 4}),
    ("Arbusto2", 1544, 272, {"tipo": 4}),
    ("Milho1", 1640, 272, {"tipo": 9, "tiles_w": 2}),
    ("Cerca3", 1744, 272, {"tipo": 2, "tiles_w": 3}),
    ("ArvoreJovem1", 1848, 272, {"tipo": 8}),
    ("Repolho2", 2128, 272, {"tipo": 10, "tiles_w": 2}),
    ("Espantalho2", 2248, 208, {"tipo": 12, "tiles_w": 1}),
    ("Milho2", 2408, 272, {"tipo": 9, "tiles_w": 1}),
    ("Arvore3", 2720, 272, {"tipo": 3}),
    ("Cerca5", 2832, 272, {"tipo": 2, "tiles_w": 3}),
    ("Arbusto3", 2920, 272, {"tipo": 4}),
    ("Arvore4", 3104, 272, {"tipo": 3}),
    ("Cerca6", 3120, 272, {"tipo": 2, "tiles_w": 4}),
    ("ArvoreJovem2", 3216, 272, {"tipo": 8}),
]
FLORES = [
    ("Flor1", 336, 288),   # em cima do murinho
    ("Flor2", 696, 176),   # no alto do penhasco
    ("Flor3", 1704, 272),  # depois da raposa 1
    ("Flor5", 2200, 208),  # no alto do paredao da caixa
    ("Flor6", 2568, 304),  # no cercado da raposa
    ("Flor8", 3000, 224),  # na lombada (pulo duplo)
]
CAIXAS = [
    ("Feno1", 856, 304, {"aparencia": 1}),  # empurrar ate o paredao
    ("Caixa2", 1976, 272, {}),   # carregar por cima do murinho
    ("Caixa3", 2440, 272, {}),   # arremessar na raposa
    ("Caixa6", 2776, 272, {}),   # contra a aguia
]
# guardas de caixa (guardas_caixa.py): (no, caixas, alcance, lado), uma por paredao que so se sobe
# com caixa: coluna 61 (x 976) e coluna 136 (x 2176)
GUARDAS = [
    ("GuardaCaixa1", ["Feno1"], (0, 0, 969, 352), (0, 0, 976, 352)),
    ("GuardaCaixa2", ["Caixa2"], (1776, 0, 393, 352), (976, 0, 1200, 352)),
]
CHECKPOINTS = [("Checkpoint1", 1032, 240), ("Checkpoint2", 2712, 272)]
VIDAS = [("Vida1", 3056, 272)]
SAIDA = (COLS * T - 120, 272)
INIMIGOS = [  # (no, cena, x, y)
    ("Raposa1", "raposa", 1728, 272),
    ("Raposa2", "raposa", 2600, 304),
    ("Aguia1", "aguia", 2880, 176),
]
# Placas (pedido 2026-12-21): so as 2 de historia. As mecanicas se aprendem pelo relevo (flor em
# cima do murinho, feno na frente do paredao, degraus no penhasco) e pelos bichos, que so falam com
# quem quiser conversar.
DICAS = [
    ("Dica1", 120, 304, "A FAZENDA DO PATO|E DA PATA"),
    ("Dica6", 656, 176, "O REI GAVIÃO LEVOU A PATA|PARA O TOPO DA TORRE!"),
]
ANIMAIS = [  # (no, bicho, x, y, olha_esquerda, falas)
    ("Galinha", "galinha", 432, 256, False,
     ["CÓ CÓ! EU VI TUDO|DO GALINHEIRO!", "O REI GAVIÃO VOOU COM|A PATA PARA A TORRE!"]),
    ("Vaca", "vaca", 496, 256, True,
     ["MUUU... A PATA SEMPRE|PASSEAVA AQUI COM VOCÊ", "A TORRE FICA DEPOIS|DO CAMINHO E DO LAGO"]),
    ("Ovelha", "ovelha", 1256, 272, False,
     ["BÉÉÉ... A PATA ADORA|FLORES, SABIA?", "COLHA AS FLORES DO CAMINHO|PARA ENTREGAR A ELA!"]),
    # ao lado da caixa do murinho: e quem conta que da para levantar (o botao PEGAR)
    ("Galinha2", "galinha", 1912, 272, False,
     ["CÓ! AS CAIXAS SÃO DO|CELEIRO, PODE PEGAR!", "COM UMA NO COLO|VOCÊ AINDA PULA, CÓ CÓ!"]),
    ("Ovelha2", "ovelha", 3176, 272, True,
     ["BÉÉÉ... A ESTRADA LEVA|AO CAMINHO DA TORRE", "VOLTE COM A PATA!|A FAZENDA ESPERA, BÉÉÉ!"]),
]
PLAYER = (88, 304)

# ext_resources: id -> (tipo, caminho); os da cena antiga mantem o id
EXT = [
    ("1_feaue", "Script", "res://scripts/nucleo/level.gd"),
    ("2_210s6", "Script", "res://scripts/cenario/parallax.gd"),
    ("3_5qvs7", "PackedScene", "res://scenes/block.tscn"),
    ("4_qbchm", "Script", "res://scripts/objetos/block.gd"),
    ("5_gxgfo", "TileSet", "res://assets/tilesets/grama_solida.tres"),
    ("6_sbw1o", "PackedScene", "res://scenes/decoracao.tscn"),
    ("7_06rsu", "Script", "res://scripts/cenario/decoracao.gd"),
    ("10_7kfc1", "PackedScene", "res://scenes/flor.tscn"),
    ("11_jne3d", "Script", "res://scripts/objetos/flor.gd"),
    ("12_nr1vm", "PackedScene", "res://scenes/caixa.tscn"),
    ("13_6a2is", "Script", "res://scripts/objetos/caixa.gd"),
    ("14_i8gw2", "PackedScene", "res://scenes/checkpoint.tscn"),
    ("15_4exn6", "Script", "res://scripts/objetos/checkpoint.gd"),
    ("16_6wmvi", "PackedScene", "res://scenes/saida.tscn"),
    ("17_7muwt", "Script", "res://scripts/objetos/saida.gd"),
    ("18_liift", "PackedScene", "res://scenes/raposa.tscn"),
    ("19_2urjh", "Script", "res://scripts/inimigos/raposa.gd"),
    ("20_x6vwi", "PackedScene", "res://scenes/dica.tscn"),
    ("21_coeiu", "Script", "res://scripts/objetos/dica.gd"),
    ("22_16x21", "PackedScene", "res://scenes/player.tscn"),
    ("23_edwa4", "Script", "res://scripts/jogador/player.gd"),
    ("24_7artv", "Script", "res://scripts/nucleo/camera.gd"),
    ("25_agua", "PackedScene", "res://scenes/agua.tscn"),
    ("26_agua", "Script", "res://scripts/cenario/agua.gd"),
    ("27_vida", "PackedScene", "res://scenes/vida.tscn"),
    ("28_vida", "Script", "res://scripts/objetos/vida.gd"),
    ("29_aguia", "PackedScene", "res://scenes/aguia.tscn"),
    ("30_aguia", "Script", "res://scripts/inimigos/aguia.gd"),
    ("90_animal", "PackedScene", "res://scenes/animal.tscn"),
]
CENA_INIMIGO = {"raposa": ("18_liift", "19_2urjh"), "aguia": ("29_aguia", "30_aguia")}
