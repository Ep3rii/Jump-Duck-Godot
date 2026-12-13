"""Texto do .tscn de uma fase: ext_resources, Level, Parallax, Moldura, camadas de tiles, grupos
de objetos e a Camera, nesta ordem."""
from gerar_partes.catalogo_objetos import CENAS, GRUPO, Z
from gerar_partes.tiles import T
from gerar_partes.valores_godot import V2, gd

ORDEM_GRUPOS = ["Decoracao", "Mecanicas", "Itens", "Entidades", "Dicas", "Jogador"]


def _ext_resources(fase):
    """(linhas dos ext_resource, {chave: id})."""
    ext = []
    ids = {}

    def add_ext(kind, path, key):
        ids[key] = "%d_%s" % (len(ext) + 1, key)
        ext.append('[ext_resource type="%s" path="%s" id="%s"]' % (kind, path, ids[key]))
    add_ext("Script", "res://scripts/nucleo/level.gd", "level")
    add_ext("Script", "res://scripts/cenario/parallax.gd", "parallax")
    add_ext("TileSet", "res://assets/tilesets/%s.tres" % fase.tileset, "tileset")
    for ts in sorted({e[2] for e in fase.extras}):
        add_ext("TileSet", "res://assets/tilesets/%s.tres" % ts, "ts_" + ts)
    add_ext("Script", "res://scripts/nucleo/camera.gd", "camera")
    if fase.falsa.cells:
        add_ext("Script", "res://scripts/objetos/parede_falsa.gd", "parede_falsa")
    for t in sorted({o[0] for o in fase.objs} | {"block"}):
        add_ext("PackedScene", "res://scenes/%s.tscn" % CENAS[t], t)
    return ext, ids


def _no_level(fase, ids, largura, altura):
    lvl = ['[node name="Level" type="Node2D"]', 'script = ExtResource("%s")' % ids["level"],
           'level_id = "%s"' % fase.level_id, "room_size = Vector2i(%d, %d)" % (largura, altura)]
    if fase.camera_offset_y != -50.0:
        lvl.append("camera_offset_y = %s" % gd(float(fase.camera_offset_y)))
    if fase.entrada_andando:
        lvl.append("entrada_andando = true")
    return lvl + [""]


def _no_parallax(fase, ids):
    par = ['[node name="Parallax" type="Node2D" parent="."]', "z_index = -990",
           'script = ExtResource("%s")' % ids["parallax"], "cenario = 1",
           "hora = %d" % fase.hora, "andar = %d" % fase.andar]
    if fase.tema:
        par.append("tema = %d" % fase.tema)
    if fase.tema_seguinte:
        par.append("tema_seguinte = %d" % fase.tema_seguinte)
    if fase.transicao is not None:
        par.append("transicao = %s" % gd(float(fase.transicao)))
    if fase.tema_anterior and fase.anterior_ate is not None:
        par.append("tema_anterior = %d" % fase.tema_anterior)
        par.append("anterior_ate = %s" % gd(float(fase.anterior_ate)))
    return par + [""]


def _moldura(ids, largura, altura):
    """Paredes e teto fora da sala (so seguram o pato)."""
    out = ['[node name="Moldura" type="Node2D" parent="."]', "z_index = -800", ""]
    for nome, pos, props in [("ParedeEsq", (-16, altura), {"tiles_h": altura // T + 8}),
                             ("ParedeDir", (largura, altura), {"tiles_h": altura // T + 8}),
                             ("Teto", (0, 0), {"tiles_w": largura // T})]:
        out += ['[node name="%s" type="Node2D" parent="Moldura" instance=ExtResource("%s")]' % (nome, ids["block"])]
        if pos != (0, 0):
            out.append("position = Vector2(%d, %d)" % pos)
        out += ["%s = %s" % (k, gd(v)) for k, v in props.items()] + [""]
    return out


def _poligonos(fase):
    """Polygon2D lisos (ex.: o fundo escuro atras do portao do topo, fase 9)."""
    out = []
    for nome, z, cor, pts in fase.poligonos:
        lista = ", ".join("%d, %d" % p for p in pts)
        out += ['[node name="%s" type="Polygon2D" parent="."]' % nome, "z_index = %d" % z,
                "color = Color(%s)" % cor, "polygon = PackedVector2Array(%s)" % lista, ""]
    return out


def _camada_tiles(nome, z, mapa, id_tileset):
    return ['[node name="%s" type="TileMapLayer" parent="." groups=["solid_tiles"]]' % nome,
            "z_index = %d" % z, 'tile_map_data = PackedByteArray("%s")' % mapa.dados(),
            'tile_set = ExtResource("%s")' % id_tileset, ""]


def _camadas(fase, ids):
    out = _camada_tiles("Terreno", -800, fase.mapa, ids["tileset"])
    for nome, m, ts in fase.extras:
        out += _camada_tiles(nome, -800, m, ids["ts_" + ts])
    for nome, m, z in fase.camadas_finas():
        out += _camada_tiles(nome, z, m, ids["tileset"])
    if fase.falsa.cells:  # fora do grupo solid_tiles: o pato atravessa
        out += ['[node name="ParedeFalsa" type="TileMapLayer" parent="."]', "z_index = -470",
                'tile_map_data = PackedByteArray("%s")' % fase.falsa.dados(),
                'tile_set = ExtResource("%s")' % ids["tileset"],
                'script = ExtResource("%s")' % ids["parede_falsa"], ""]
    return out


def _objeto(grupo, tipo, nome, x, y, props, ids):
    out = ['[node name="%s" type="Node2D" parent="%s" instance=ExtResource("%s")]' % (nome, grupo, ids[tipo])]
    if (x, y) != (0, 0):
        out.append("position = %s" % V2((x, y)).gd())
    out += ["%s = %s" % (k, gd(v)) for k, v in props.items()]
    return out + [""]


def _grupos(fase, ids):
    presentes = {GRUPO[o[0]] for o in fase.objs}
    out = []
    for g in [g for g in ORDEM_GRUPOS if g in presentes]:
        out += ['[node name="%s" type="Node2D" parent="."]' % g, "z_index = %d" % Z[g], ""]
        for tipo, nome, (x, y), props in [o for o in fase.objs if GRUPO[o[0]] == g]:
            out += _objeto(g, tipo, nome, x, y, props, ids)
    return out


def tscn(fase):
    largura, altura = fase.mapa.cols * T, fase.mapa.rows * T
    ext, ids = _ext_resources(fase)
    out = ["[gd_scene format=4]", ""] + ext + [""]
    out += _no_level(fase, ids, largura, altura)
    out += _no_parallax(fase, ids)
    out += _moldura(ids, largura, altura)
    out += _poligonos(fase)
    out += _camadas(fase, ids)
    out += _grupos(fase, ids)
    out += ['[node name="Camera" type="Camera2D" parent="."]', "anchor_mode = 0",
            'script = ExtResource("%s")' % ids["camera"], ""]
    return "\n".join(out)
