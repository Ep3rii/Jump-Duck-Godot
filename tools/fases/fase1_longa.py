"""Fase 1 longa (A FAZENDA, scenes/tutorial.tscn): monta a fase inteira a partir deste script.

A fase ensina, em secoes curtas com um mini desafio cada (placa so na PRIMEIRA vez de cada
mecanica nova; pedido 2026-11-28d):
  movimento do pato  andar e pular o murinho, pulo duplo, olhar (CIMA/BAIXO), queda alta x
                     descer pelo cipo, laguinho raso (nadar e mergulhar), pisar na raposa,
                     subir pelo cipo;
  caixas             empurrar o feno ate o paredao, carregar a caixa por cima do murinho e
                     pousar, arremessar a caixa na raposa (no cercado), caixa para alcancar a
                     flor alta, empilhar duas caixas (arremessando uma em cima da outra);
  inimigos leves     raposas e uma aguia (com caixa por perto), depois do aprendizado.
Sem placa de pressao, porta nem chave (isso fica so na torre).

O comeco (colunas 0..75: moinho, murinho, pulo duplo, escada, penhasco com cipo, feno e
paredao) e copiado do Terreno que ja esta na cena, menos as celulas de TIRA_COPIA (murinho e
paredao do feno mais baixos para o pulo de 30 px); o resto e montado aqui.
Pulo do pato (spd_pulo -3.75): o simples sobe 1 bloco e o duplo 3 (60 px); revalidado com
tools/fases/revalida_fases.py tutorial. No fim fica o mesmo trecho final de antes, deslocado: placa de saida (Saida),
estrada da camada ChaoSeguinte (tools/fases/mescla_fim.py, chamado daqui com as colunas novas)
e o Parallax com tema_seguinte.

Idempotente: pode rodar de novo (so le as colunas 0..75 da cena atual).
Uso: python tools/fases/fase1_longa.py          grava scenes/tutorial.tscn e mostra o mapa
     python tools/fases/fase1_longa.py --previa  so mostra o mapa ascii e confere (nao grava)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402

FASE = "tutorial"
T = 16
COLS = 320           # 5120 px (a fase antiga tinha 1952)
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
RELEVO = [
    (76, 83, 17),     # ovelha e cerca
    (84, 91, 20),     # laguinho raso (agua nas linhas 17..19, fundo na 20)
    (92, 126, 17),    # raposa 1 e flor
    (127, 127, 17),   # pe do cipo 2
    (128, 137, 10),   # beirada alta (so pelo cipo): flor
    (138, 139, 13),   # descida da beirada em degraus de no maximo 3 (pulo + 48 px < 96)
    (140, 141, 15),
    (142, 157, 17),   # caixa 2
    (158, 159, 15),   # murinho de 2 (a caixa nao passa empurrada: carregue)
    (160, 167, 17),   # pouse a caixa e empurre ate o paredao
    (168, 175, 13),   # paredao de 4 (caixa + pulo duplo; sem a caixa faltam 64 px > 60)
    (176, 179, 15),
    (180, 187, 17),   # caixa 3
    (188, 199, 19),   # cercado da raposa 2 (2 abaixo)
    (200, 225, 17),   # checkpoint 2, flor alta, caixas 4 e 5
    (226, 233, 12),   # paredao de 5 (duas caixas + pulo duplo; com uma so faltam 64 px)
    (234, 237, 14),
    (238, 257, 17),   # aguia e caixa 6
    (258, 262, 15),   # lombada
    (263, 279, 17),   # raposa 3, vida extra
    (280, 283, 14),   # lombada com flor (pulo duplo)
    (284, COLS - 1, 17),  # fazenda do fim e estrada
]
# Ajustes do comeco copiado (pulo de 30 px, pedido 2026-11-28d): celulas tiradas das colunas
# 0..75 (idempotente: tirar de novo nao muda nada).
#  - murinho das colunas 20-21 baixou para 1 bloco (o pulo simples sobe 1 bloco, nao 2);
#  - paredao do feno (colunas 61..75) baixou para 4 blocos (linha 15): com o feno (16 px) faltam
#    48 px (o duplo vai a 60); sem o feno faltam 64.
TIRA_COPIA = [(20, 17), (21, 17)] + [(x, 14) for x in range(61, 76)]
# blocos soltos (coluna, linha): a laje da flor alta (alcancada de cima de uma caixa)
SOLTOS = [(212, 13), (213, 13)]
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
    ("Arbusto2", 1560, 272, {"tipo": 4}),
    ("Milho1", 1660, 272, {"tipo": 9, "tiles_w": 2}),
    ("Cerca3", 1800, 272, {"tipo": 2, "tiles_w": 3}),
    ("ArvoreJovem1", 2088, 160, {"tipo": 8}),
    ("Cerca4", 2288, 272, {"tipo": 2, "tiles_w": 3}),
    ("Repolho2", 2640, 272, {"tipo": 10, "tiles_w": 2}),
    ("Espantalho2", 2760, 208, {"tipo": 12, "tiles_w": 1}),
    ("Milho2", 2920, 272, {"tipo": 9, "tiles_w": 1}),
    ("Arvore3", 3232, 272, {"tipo": 3}),
    ("Cenoura2", 3680, 192, {"tipo": 11, "tiles_w": 2}),
    ("Cerca5", 3808, 272, {"tipo": 2, "tiles_w": 3}),
    ("Milho3", 4064, 272, {"tipo": 9, "tiles_w": 2}),
    ("Arbusto3", 4232, 272, {"tipo": 4}),
    ("Arvore4", 4600, 272, {"tipo": 3}),
    ("Cerca6", 4640, 272, {"tipo": 2, "tiles_w": 5}),
    ("Repolho3", 4776, 272, {"tipo": 10, "tiles_w": 1}),
    ("ArvoreJovem2", 4880, 272, {"tipo": 8}),
]
MECANICAS = [
    ("Cipo1", 768, 304, {"tiles_h": 8, "encosto_x": -7}),   # desce o penhasco
    ("Cipo2", 2032, 272, {"tiles_h": 7, "encosto_x": 6}),   # sobe para a beirada alta
]
FLORES = [
    ("Flor1", 336, 288),   # em cima do murinho
    ("Flor2", 696, 176),   # no alto do penhasco
    ("Flor3", 1880, 272),  # depois da raposa 1
    ("Flor4", 1408, 320),  # no fundo do laguinho (mergulhe)
    ("Flor5", 2152, 160),  # na beirada alta do cipo
    ("Flor6", 3080, 304),  # no cercado da raposa
    ("Flor7", 3408, 208),  # na laje alta (de cima de uma caixa)
    ("Flor8", 4512, 224),  # na lombada (pulo duplo)
]
CAIXAS = [
    ("Feno1", 856, 304, {"aparencia": 1}),  # empurrar ate o paredao
    ("Caixa2", 2488, 272, {}),   # carregar por cima do murinho
    ("Caixa3", 2952, 272, {}),   # arremessar na raposa
    ("Caixa4", 3464, 272, {}),   # flor alta e depois empilhar
    ("Caixa5", 3608, 272, {}),   # encostada no paredao de 6
    ("Caixa6", 3896, 272, {}),   # contra a aguia
]
CHECKPOINTS = [("Checkpoint1", 1032, 240), ("Checkpoint2", 3320, 272)]
VIDAS = [("Vida1", 4440, 272)]
SAIDA = (COLS * T - 120, 272)
INIMIGOS = [  # (no, cena, x, y)
    ("Raposa1", "raposa", 1728, 272),
    ("Raposa2", "raposa", 3112, 304),
    ("Aguia1", "aguia", 4000, 176),
    ("Raposa3", "raposa", 4336, 272),
]
# Placas (pedido 2026-11-28d: MENOS placas): as 2 de historia e no maximo 1 por mecanica nova,
# juntando os textos (pulo + pulo duplo; cipo para descer e subir; carregar + pousar). Olhar em
# volta, subir numa caixa e empilhar ficaram sem placa (a Galinha2 fala das caixas empilhadas).
DICAS = [
    ("Dica1", 120, 304, "A FAZENDA DO PATO|E DA PATA"),
    ("Dica2", 280, 304, "PULAR: SOBE O MURINHO.|NO AR, PULE DE NOVO:|PULO DUPLO!"),
    ("Dica6", 656, 176, "O REI GAVIÃO LEVOU A PATA|PARA O TOPO DA TORRE!"),
    ("Dica5", 744, 176, "QUEDA ALTA MACHUCA!|NO CIPÓ, BAIXO DESCE|E CIMA SOBE"),
    ("Dica7", 808, 304, "EMPURRE O FENO ATÉ O|PAREDÃO E SUBA NELE"),
    ("Dica8", 1328, 272, "O PATO NADA! SEGURE|BAIXO PARA MERGULHAR"),
    ("Dica9", 1608, 272, "PULE NA CABEÇA DA|RAPOSA PARA ESPANTÁ-LA"),
    ("Dica11", 2424, 272, "PEGAR: LEVANTA A CAIXA.|DÁ PARA PULAR COM ELA.|BAIXO + PEGAR: POUSA"),
    ("Dica13", 2888, 272, "PEGAR DE NOVO: ARREMESSA.|ACERTE A RAPOSA!"),
    ("Dica16", 3864, 272, "ÁGUIA! QUANDO O BICO|PRENDER, PISE NELA"),
]
ANIMAIS = [  # (no, bicho, x, y, olha_esquerda, falas)
    ("Galinha", "galinha", 432, 256, False,
     ["CÓ CÓ! EU VI TUDO|DO GALINHEIRO!", "O REI GAVIÃO VOOU COM|A PATA PARA A TORRE!"]),
    ("Vaca", "vaca", 496, 256, True,
     ["MUUU... A PATA SEMPRE|PASSEAVA AQUI COM VOCÊ", "A TORRE FICA DEPOIS|DO CAMINHO E DO LAGO"]),
    ("Porco", "porco", 1176, 240, True,
     ["OINC! NUNCA VI O REI|GAVIÃO TÃO BRAVO!", "TRAGA A PATA DE VOLTA!|A FAZENDA ESPERA, OINC!"]),
    ("Ovelha", "ovelha", 1256, 272, False,
     ["BÉÉÉ... A PATA ADORA|FLORES, SABIA?", "COLHA AS FLORES DO CAMINHO|PARA ENTREGAR A ELA!"]),
    ("Galinha2", "galinha", 3272, 272, True,
     ["CÓ! AS CAIXAS SÃO DO|CELEIRO, PODE USAR!", "EMPILHADAS, ELAS VIRAM|UMA ESCADA, CÓ CÓ!"]),
    ("Ovelha2", "ovelha", 4720, 272, True,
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
    ("8_4gq6d", "PackedScene", "res://scenes/escalavel.tscn"),
    ("9_mjrbb", "Script", "res://scripts/objetos/escalavel.gd"),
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


# ---------------------------------------------------------------- terreno
def monta_terreno(antigo):
    cells = {}
    for (x, y), v in antigo.items():
        if x <= COPIA_ATE and (x, y) not in TIRA_COPIA:
            cells[(x, y)] = v
    for c0, c1, topo in RELEVO:
        for x in range(c0, c1 + 1):
            for y in range(topo, ROWS):
                cells[(x, y)] = CHEIO
    for q in SOLTOS:
        cells[q] = CHEIO
    return cells


def topo_em(cells, x):
    """Linha do primeiro bloco solido da coluna x (de cima para baixo), ou None."""
    ys = [y for (cx, y) in cells if cx == x and (cx, y) not in SOLTOS]
    return min(ys) if ys else None


# ---------------------------------------------------------------- texto da cena
def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return '"%s"' % v
    raise TypeError(v)


class Cena:
    def __init__(self, uids):
        self.linhas = []
        self.uids = uids

    def no(self, nome, tipo=None, pai=None, inst=None, extra_cab="", props=()):
        cab = '[node name="%s"' % nome
        if tipo:
            cab += ' type="%s"' % tipo
        if pai is not None:
            cab += ' parent="%s"' % pai
        if nome in self.uids:
            cab += " unique_id=%s" % self.uids[nome]
        cab += extra_cab
        if inst:
            cab += ' instance=ExtResource("%s")' % inst
        cab += "]"
        self.linhas.append("")
        self.linhas.append(cab)
        for k, v in props:
            self.linhas.append("%s = %s" % (k, v))


def uids_atuais(s):
    import re
    return {m.group(1): m.group(2) for m in re.finditer(r'\[node name="([^"]+)"[^\]]*unique_id=(\d+)', s)}


def pos(x, y):
    return "Vector2(%d, %d)" % (x, y)


def monta_cena(antiga, cells):
    uids = uids_atuais(antiga)
    _, head, _ = cu.celulas(antiga)
    c = Cena(uids)
    c.linhas.append("[gd_scene format=4]")
    c.linhas.append("")
    for i, tipo, path in EXT:
        c.linhas.append('[ext_resource type="%s" path="%s" id="%s"]' % (tipo, path, i))
    c.no("Level", "Node2D", props=[("script", 'ExtResource("1_feaue")'), ("level_id", '"tutorial"'),
                                   ("room_size", "Vector2i(%d, %d)" % (COLS * T, ROWS * T))])
    c.no("Parallax", "Node2D", ".", props=[("z_index", -990), ("script", 'ExtResource("2_210s6")'),
                                           ("hora", 0), ("mostrar_torre", "true"), ("torre_distancia", 0),
                                           ("tema", 1), ("tema_seguinte", 2)])
    c.no("Moldura", "Node2D", ".", props=[("z_index", -800)])
    blk = [("script", 'ExtResource("4_qbchm")')]
    c.no("ParedeEsq", "Node2D", "Moldura", "3_5qvs7", props=[("position", pos(-16, ROWS * T))] + blk + [("tiles_h", 30)])
    c.no("ParedeDir", "Node2D", "Moldura", "3_5qvs7", props=[("position", pos(COLS * T, ROWS * T))] + blk + [("tiles_h", 30)])
    c.no("Teto", "Node2D", "Moldura", "3_5qvs7", props=blk + [("tiles_w", COLS)])
    ordenadas = dict(sorted(cells.items(), key=lambda kv: (kv[0][0], kv[0][1])))
    c.no("Terreno", "TileMapLayer", ".", extra_cab=' groups=["solid_tiles"]',
         props=[("z_index", -800), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, ordenadas)),
                ("scale", "Vector2(1, 1)"), ("tile_set", 'ExtResource("5_gxgfo")')])
    # (a camada ChaoSeguinte, a estrada, e refeita por mescla_fim logo depois)
    c.no("Agua", "Node2D", ".", props=[("z_index", -480)])
    lx, ly, lw, lh = LAGO
    c.no("LagoFazenda", "Node2D", "Agua", "25_agua",
         props=[("position", pos(lx, ly)), ("script", 'ExtResource("26_agua")'), ("tiles_w", lw), ("tiles_h", lh)])
    c.no("Decoracao", "Node2D", ".", props=[("z_index", -900)])
    for nome, x, y, extra in DECORACAO:
        props = [("position", pos(x, y)), ("script", 'ExtResource("7_06rsu")')]
        props += [(k, fmt(v)) for k, v in extra.items()]
        c.no(nome, "Node2D", "Decoracao", "6_sbw1o", props=props)
    c.no("Mecanicas", "Node2D", ".", props=[("z_index", -750)])
    for nome, x, y, extra in MECANICAS:
        props = [("position", pos(x, y)), ("script", 'ExtResource("9_mjrbb")')]
        props += [(k, fmt(v)) for k, v in extra.items()]
        c.no(nome, "Node2D", "Mecanicas", "8_4gq6d", props=props)
    c.no("Itens", "Node2D", ".", props=[("z_index", -700)])
    for nome, x, y in FLORES:
        c.no(nome, "Node2D", "Itens", "10_7kfc1", props=[("position", pos(x, y)), ("script", 'ExtResource("11_jne3d")')])
    for nome, x, y, extra in CAIXAS:
        props = [("position", pos(x, y)), ("script", 'ExtResource("13_6a2is")')]
        props += [(k, fmt(v)) for k, v in extra.items()]
        c.no(nome, "Node2D", "Itens", "12_nr1vm", props=props)
    for nome, x, y in CHECKPOINTS:
        c.no(nome, "Node2D", "Itens", "14_i8gw2", props=[("position", pos(x, y)), ("script", 'ExtResource("15_4exn6")')])
    for nome, x, y in VIDAS:
        c.no(nome, "Node2D", "Itens", "27_vida", props=[("position", pos(x, y)), ("script", 'ExtResource("28_vida")')])
    c.no("Saida", "Node2D", "Itens", "16_6wmvi", props=[("position", pos(*SAIDA)), ("script", 'ExtResource("17_7muwt")')])
    c.no("Entidades", "Node2D", ".", props=[("z_index", -600)])
    for nome, cena, x, y in INIMIGOS:
        sc, sg = CENA_INIMIGO[cena]
        c.no(nome, "Node2D", "Entidades", sc, props=[("position", pos(x, y)), ("script", 'ExtResource("%s")' % sg)])
    c.no("Dicas", "Node2D", ".", props=[("z_index", -450)])
    for nome, x, y, texto in DICAS:
        c.no(nome, "Node2D", "Dicas", "20_x6vwi",
             props=[("position", pos(x, y)), ("script", 'ExtResource("21_coeiu")'), ("texto", '"%s"' % texto)])
    c.no("Animais", "Node2D", ".", props=[("z_index", -450)])
    for nome, bicho, x, y, esq, falas in ANIMAIS:
        lista = ", ".join('"%s"' % f for f in falas)
        c.no(nome, None, "Animais", "90_animal",
             props=[("position", pos(x, y)), ("bicho", '"%s"' % bicho), ("olha_esquerda", fmt(esq)),
                    ("falas", "PackedStringArray(%s)" % lista)])
    c.no("Jogador", "Node2D", ".", props=[("z_index", -500)])
    c.no("Player", "Node2D", "Jogador", "22_16x21", props=[("position", pos(*PLAYER)), ("script", 'ExtResource("23_edwa4")')])
    c.no("Camera", "Camera2D", ".", props=[("anchor_mode", 0), ("script", 'ExtResource("24_7artv")')])
    return "\n".join(c.linhas) + "\n"


# ---------------------------------------------------------------- conferencias
def solido(cells, x, y):
    return (int(x // T), int(y // T)) in cells


def confere(cells):
    erros = []
    agua = set()
    lx, ly, lw, lh = LAGO
    for i in range(lw):
        for j in range(lh):
            agua.add((lx // T + i, ly // T - 1 - j))
    for q in agua:
        if q in cells:
            erros.append("agua dentro do chao em %s" % (q,))
    for i in range(lw):
        if (lx // T + i, ly // T) not in cells:
            erros.append("lago sem fundo na coluna %d" % (lx // T + i))

    def no_chao(nome, x, y, larg=1):
        # pe em cima de bloco solido e corpo fora dele (larg em px a partir de x)
        for px in range(int(x), int(x + larg)):
            if not solido(cells, px, y) or solido(cells, px, y - 1):
                erros.append("%s fora do chao (x=%d, y=%d)" % (nome, px, y))
                return

    for nome, x, y, extra in DECORACAO:
        tipo = extra.get("tipo", 0)
        w = extra.get("tiles_w", 3)
        if tipo == 2:
            no_chao(nome, x, y, w * T)
        elif tipo in (9, 10, 11):
            no_chao(nome, x - 16, y, w * 32)
        else:
            no_chao(nome, x - 4, y, 8)
    for lista in (FLORES, CHECKPOINTS, VIDAS):
        for nome, x, y in lista:
            if (int(x // T), int((y - 1) // T)) in agua:
                no_chao(nome, x - 4, y, 8)  # no fundo do lago
            else:
                no_chao(nome, x - 4, y, 8)
    for nome, x, y, _ in CAIXAS:
        no_chao(nome, x - 8, y, 16)
    for nome, x, y, _ in DICAS:
        no_chao(nome, x - 3, y, 6)
    for nome, _, x, y, _, _ in ANIMAIS:
        no_chao(nome, x - 4, y, 8)
    no_chao("Saida", SAIDA[0] - 4, SAIDA[1], 8)
    no_chao("Player", PLAYER[0] - 6, PLAYER[1], 12)
    for nome, cena, x, y in INIMIGOS:
        if cena == "raposa":
            no_chao(nome, x - 6, y, 12)
    # placas e animais (CIMA conversa / le) longe uns dos outros
    falam = [(n, x, y) for n, x, y, _ in DICAS] + [(n, x, y) for n, _, x, y, _, _ in ANIMAIS]
    for i, (a, ax, ay) in enumerate(falam):
        for b, bx, by in falam[i + 1:]:
            if abs(ax - bx) < 64 and abs(ay - by) < 48:
                erros.append("%s e %s perto demais (%d px)" % (a, b, abs(ax - bx)))
    # cipos: pe no chao, topo na altura da beirada
    for nome, x, y, extra in MECANICAS:
        topo = y - extra["tiles_h"] * T
        lado = int(x // T) + (-1 if extra["encosto_x"] < 0 else 1)
        if not solido(cells, x + 8, y) or topo_em(cells, lado) * T != topo:
            erros.append("%s: pe ou topo fora do lugar" % nome)
    # degraus: subir mais de 3 blocos (o pulo duplo sobe 60 px) so com caixa ou cipo
    subida_ajuda = {168: "caixa", 226: "duas caixas", 128: "cipo", 92: "sai do lago"}
    # descidas: o player.gd marca o inicio da queda no APICE do pulo, entao quem pula
    # da borda cai a altura do degrau + PULO_APICE; precisa ficar abaixo de QUEDA_DANO
    queda_ajuda = {84: "lago"}
    max_descida = int((QUEDA_DANO - PULO_APICE - 1) // T)  # = 4 blocos (64 + 30 < 96)
    for x in range(COPIA_ATE, COLS - 1):
        a, b = topo_em(cells, x), topo_em(cells, x + 1)
        if a - b > SOBE_DUPLO and (x + 1) not in subida_ajuda:
            erros.append("degrau de %d blocos na coluna %d sem ajuda" % (a - b, x + 1))
        if b - a > max_descida and (x + 1) not in queda_ajuda:
            erros.append("queda de %d blocos na coluna %d (pulando: %d px >= %d)"
                         % (b - a, x + 1, (b - a) * T + PULO_APICE, QUEDA_DANO))
    return erros


def mapa(cells, c0=0, c1=COLS - 1):
    marcas = {}
    lx, ly, lw, lh = LAGO
    for i in range(lw):
        for j in range(lh):
            marcas[(lx // T + i, ly // T - 1 - j)] = "~"
    for lista, ch in ((FLORES, "*"), (CHECKPOINTS, "C"), (VIDAS, "V")):
        for nome, x, y in lista:
            marcas[(int(x // T), int((y - 1) // T))] = ch
    for nome, x, y, _ in CAIXAS:
        marcas[(int(x // T), int((y - 1) // T))] = "b"
    for nome, x, y, _ in DICAS:
        marcas[(int(x // T), int((y - 1) // T))] = "?"
    for nome, cena, x, y in INIMIGOS:
        marcas[(int(x // T), int((y - 1) // T))] = "R" if cena == "raposa" else "A"
    for nome, _, x, y, _, _ in ANIMAIS:
        marcas[(int(x // T), int((y - 1) // T))] = "a"
    for nome, x, y, extra in MECANICAS:
        for j in range(extra["tiles_h"]):
            marcas.setdefault((int(x // T), int(y // T) - 1 - j), "|")
    marcas[(int(SAIDA[0] // T), int((SAIDA[1] - 1) // T))] = "S"
    marcas[(int(PLAYER[0] // T), int((PLAYER[1] - 1) // T))] = "P"
    out = []
    for y in range(ROWS):
        linha = ""
        for x in range(c0, c1 + 1):
            if (x, y) in marcas:
                linha += marcas[(x, y)]
            elif (x, y) in cells:
                linha += "#"
            else:
                linha += "."
        out.append("%3d %s" % (y, linha))
    return "\n".join(out)


def principal(gravar):
    antiga = cu.ler(FASE)
    _, _, antigo = cu.celulas(antiga)
    cells = monta_terreno(antigo)
    for c0 in range(0, COLS, 110):
        print("colunas %d..%d" % (c0, min(COLS, c0 + 110) - 1))
        print(mapa(cells, c0, min(COLS, c0 + 110) - 1))
    erros = confere(cells)
    for e in erros:
        print("ERRO:", e)
    print("flores: %d  placas: %d  animais: %d  sala: %dx%d" % (len(FLORES), len(DICAS), len(ANIMAIS),
                                                               COLS * T, ROWS * T))
    if not gravar:
        return
    if erros:
        sys.exit("nao gravei: corrija os erros acima")
    cu.gravar(FASE, monta_cena(antiga, cells))
    # estrada do fim (ChaoSeguinte) nas colunas novas, com o mesmo codigo de antes
    import mescla_fim
    entrada, tema, seguinte, (tipo, _, _), aberturas = mescla_fim.FASES[FASE]
    mescla_fim.FASES[FASE] = (entrada, tema, seguinte, (tipo, ESTRADA[0], ESTRADA[1]), aberturas)
    mescla_fim.mescla(FASE)
    print("gravado:", cu.caminho(FASE))


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
