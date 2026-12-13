class_name SecaoRaposa
extends RefCounted
## Raposa: vira na parede, nao sai da plataforma, machuca de lado e cai no pisao.

const BlockScene := preload("res://scenes/block.tscn")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _raposa: Node2D


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _vira_na_parede()
	await _nao_sai_da_plataforma()
	await _encostar_e_pisao()


func _vira_na_parede() -> void:
	print("-- raposa: parede, beirada, encostar e pisao")
	_raposa = mundo.raposa()
	mundo.reset_player(Vector2(29, 624))
	_raposa.position = Vector2(1440, 480)
	_raposa.start_x = 1440.0
	_raposa.dir = -1
	var wall := BlockScene.instantiate()
	wall.position = Vector2(1380, 480.0)  # parede de 1380 a 1396
	wall.tiles_w = 1
	wall.tiles_h = 2
	arvore.current_scene.add_child(wall)
	var fox_min := 9999.0
	for i in 200:
		await comandos.frames(1)
		fox_min = minf(fox_min, _raposa.position.x)
	verifica.check(fox_min - 8.0 >= 1396.0 and fox_min - 8.0 <= 1398.0,
		"vira encostando na parede (menor x=%.1f)" % fox_min)
	verifica.check(_raposa.position.x > fox_min, "depois de virar volta a andar")
	wall.queue_free()


func _nao_sai_da_plataforma() -> void:
	_raposa.position = Vector2(992, 576)  # plataforma de 976 a 1008
	_raposa.start_x = 992.0
	var min_x := 9999.0
	var max_x := -9999.0
	for i in 300:
		await comandos.frames(1)
		min_x = minf(min_x, _raposa.position.x)
		max_x = maxf(max_x, _raposa.position.x)
	verifica.check(min_x >= 976.0 - 10.0 and max_x <= 1008.0 + 10.0 and max_x - min_x > 4.0,
		"nao sai da plataforma (%.1f..%.1f)" % [min_x, max_x])


func _encostar_e_pisao() -> void:
	_raposa.position = Vector2(1440, 480)
	_raposa.start_x = 1440.0
	_raposa.dir = -1  # andando na direcao do pato
	mundo.reset_player(Vector2(1420, 480))
	await comandos.frames(40)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "encostar de lado machuca")
	verifica.check(_raposa.derrota_inicio() >= 0, "raposa tem os 16 quadros de derrota na tira")
	mundo.reset_player(Vector2(_raposa.position.x, 440))
	mundo.player().corpo.spdv = 3.0
	await comandos.frames(8)
	verifica.check(not is_instance_valid(_raposa) or _raposa.is_queued_for_deletion() or _raposa.derrotado, "pisao derrota a raposa")
	verifica.check(mundo.player().corpo.spdv < 0.0 or mundo.player().position.y < 440.0, "pato quica depois do pisao")
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "pisao nao machuca")
