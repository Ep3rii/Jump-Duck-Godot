class_name SecaoColisaoEItens
extends RefCounted
## Colisao por tile, vida extra, perigo e checkpoints (invisiveis, vale o ultimo pego).

const PerigoScene := preload("res://scenes/perigo.tscn")
const VidaScene := preload("res://scenes/vida.tscn")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _tile_solido()
	await _vida_extra()
	await _checkpoint_e_perigo()
	await _checkpoint_invisivel()


func _tile_solido() -> void:
	print("-- colisao por tile com custom data 'solid'")
	var layer := TileMapLayer.new()
	var ts := TileSet.new()
	ts.tile_size = Vector2i(16, 16)
	ts.add_custom_data_layer()
	ts.set_custom_data_layer_name(0, "solid")
	ts.set_custom_data_layer_type(0, TYPE_BOOL)
	var src := TileSetAtlasSource.new()
	src.texture = load("res://assets/sprites/arte/bloco.png")
	src.texture_region_size = Vector2i(16, 16)
	src.create_tile(Vector2i.ZERO)
	ts.add_source(src, 0)
	src.get_tile_data(Vector2i.ZERO, 0).set_custom_data("solid", true)
	layer.tile_set = ts
	layer.add_to_group("solid_tiles")
	arvore.current_scene.add_child(layer)
	for cx in range(10, 16):
		layer.set_cell(Vector2i(cx, 25), 0, Vector2i.ZERO)  # chao em y = 400
	mundo.reset_player(Vector2(200, 370))
	await comandos.frames(60)
	verifica.check(mundo.player().position.y == 400.0, "pousa em cima do tile solido (y=%.1f)" % mundo.player().position.y)
	layer.queue_free()
	await comandos.frames(1)


func _vida_extra() -> void:
	print("-- vida extra")
	mundo.reset_player(Vector2(29, 624))
	var vida := VidaScene.instantiate()
	vida.position = Vector2(200, 624)
	arvore.current_scene.add_child(vida)
	mundo.player().position = Vector2(200, 624)
	await comandos.frames(3)
	verifica.check(is_instance_valid(vida) and not vida.is_queued_for_deletion(), "com vida cheia o coracao fica")
	mundo.player().position = Vector2(29, 624)
	Game.partida.player_lives = 2
	await comandos.frames(2)
	mundo.player().position = Vector2(200, 624)
	await comandos.frames(3)
	verifica.check(Game.partida.player_lives == 3, "coracao devolve 1 vida")
	verifica.check(not is_instance_valid(vida) or vida.is_queued_for_deletion(), "coracao some ao ser pego")


func _checkpoint_e_perigo() -> void:
	print("-- checkpoint e perigo")
	mundo.reset_player(Vector2(29, 624))
	verifica.check(not Game.partida.has_checkpoint, "comeca sem checkpoint")
	mundo.player().position = Vector2(960, 352)
	await comandos.frames(3)
	verifica.check(Game.partida.has_checkpoint and Game.partida.checkpoint_pos == Vector2(960, 352), "passar no checkpoint ativa")
	var hz := PerigoScene.instantiate()
	hz.position = Vector2(300, 624)  # 300..348 x 608..624, em cima do chao
	hz.tiles_w = 3
	arvore.current_scene.add_child(hz)
	mundo.reset_player(Vector2(320, 624))
	await comandos.frames(3)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "perigo custa 1 vida")
	verifica.check(mundo.player().position.distance_to(Vector2(960, 352)) < 4.0,
		"perigo leva ao checkpoint (%s)" % [mundo.player().position])
	hz.queue_free()
	await comandos.frames(1)


func _checkpoint_invisivel() -> void:
	print("-- checkpoint invisivel: pego uma vez so, vale o ultimo")
	var cp_a: Node2D = null
	for c in arvore.get_nodes_in_group("checkpoint"):
		if (c as Node2D).position == Vector2(960, 352):
			cp_a = c
	verifica.check(cp_a != null and cp_a.pego and cp_a.get_child_count() == 0 and cp_a.get_mask() == Rect2(954, 328, 12, 24),
		"o checkpoint A foi pego, nao tem bandeira nem filhos e toca na mesma area de antes")
	var cp_b: Node2D = load("res://scenes/checkpoint.tscn").instantiate()
	cp_b.position = Vector2(200, 624)
	arvore.current_scene.add_child(cp_b)
	mundo.player().position = Vector2(200, 624)
	await comandos.frames(3)
	verifica.check(cp_b.pego and Game.partida.checkpoint_pos == Vector2(200, 624), "passar no checkpoint B: ele vira o ponto de volta")
	mundo.player().position = Vector2(960, 352)  # voltando ate A
	await comandos.frames(3)
	verifica.check(cp_a.pego and Game.partida.checkpoint_pos == Vector2(200, 624),
		"voltar ao checkpoint A nao o reativa: vale o ultimo pego (%s)" % [Game.partida.checkpoint_pos])
	Game.partida.checkpoint_pos = Vector2.ZERO
	mundo.player().position = Vector2(29, 624)
	await comandos.frames(2)
	mundo.player().position = Vector2(200, 624)  # passar de novo pelo B
	await comandos.frames(3)
	verifica.check(Game.partida.checkpoint_pos == Vector2.ZERO and not cp_b.activate(),
		"passar de novo por um checkpoint ja pego nao chama set_checkpoint")
	Game.partida.checkpoint_pos = Vector2(960, 352)
	cp_b.queue_free()
	await comandos.frames(1)
