"""monta_cena: o texto inteiro de scenes/tutorial.tscn a partir das tabelas e do terreno."""
import cena_util as cu
from fase1_longa_partes.dados import (ANIMAIS, CAIXAS, CENA_INIMIGO, CHECKPOINTS, COLS, DECORACAO,
                                      DICAS, EXT, FLORES, INIMIGOS, LAGO, MECANICAS, PLAYER, ROWS,
                                      SAIDA, VIDAS, T)
from fase1_longa_partes.texto_cena import Cena, fmt, pos, uids_atuais


def _level_e_moldura(c, head, cells):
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


def _agua_e_cenario(c):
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


def _itens(c):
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


def _personagens_e_camera(c):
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


def monta_cena(antiga, cells):
    uids = uids_atuais(antiga)
    _, head, _ = cu.celulas(antiga)
    c = Cena(uids)
    _level_e_moldura(c, head, cells)
    _agua_e_cenario(c)
    _itens(c)
    _personagens_e_camera(c)
    return "\n".join(c.linhas) + "\n"
