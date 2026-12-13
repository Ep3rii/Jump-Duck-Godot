class_name SecaoFaseFinalDerrota
extends RefCounted
## Fase final: etapa 2, derrota do Rei, saida e a tela que leva a cutscene final.

const VidaScene := preload("res://scenes/vida.tscn")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var espera_chefe: EsperaChefeTeste
var _rei: Node2D
var _arena: ArenaChefe
var _saida: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	espera_chefe = contexto.espera_chefe


func rodar(rei: Node2D, arena: ArenaChefe, saida: PortaoArena) -> void:
	_rei = rei
	_arena = arena
	_saida = saida
	await _etapa_2()
	await _derrota()
	await _conclui_a_fase()


func _etapa_2() -> void:
	print("-- etapa 2")
	_rei.hp = 6
	Game.partida.boss_hp = 6
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(400, 152)
	_rei.ciclo.force_state("atordoado", 999)
	mundo.reset_player(ArenaFinalTeste.ponto(400, 118))
	mundo.player().corpo.spdv = 2.0
	await comandos.frames(12)
	verifica.check(is_instance_valid(_rei) and _rei.hp == 5 and _rei.corpo.state == "transicao" and _rei.corpo.stage == 2,
		"com 5 de vida perdida vai para a etapa 2")
	verifica.check(arvore.get_nodes_in_group("item").filter(func(n): return n.scene_file_path == VidaScene.resource_path).size() >= 1,
		"deixa cair um coracao")
	var coracoes := func() -> int:
		return arvore.get_nodes_in_group("item").filter(
			func(n): return n.scene_file_path == VidaScene.resource_path and not n.is_queued_for_deletion()).size()
	var n_cor: int = coracoes.call()
	_rei.vida.start_transition()
	verifica.check(coracoes.call() == n_cor, "etapa 2 de novo nao solta um 2o coracao")
	await espera_chefe.wait_boss(_rei, "voo", 200)
	verifica.check(_rei.corpo.dives_left == 5 and _rei.ritmo.dive_speed() > 4.0, "etapa 2: 5 mergulhos e mais rapido")
	verifica.check(_rei.vida.nivel_dano() == 3 and _rei.voo.altura_pairar() > _rei.altura_voo,
		"etapa 2: cores apagadas e voo mais baixo e pesado")


func _derrota() -> void:
	print("-- derrota")
	for k in 5:
		if not is_instance_valid(_rei) or _rei.is_queued_for_deletion():
			break
		_rei._hurt_until = -1
		_rei.position = ArenaFinalTeste.ponto(400, 152)
		_rei.ciclo.force_state("atordoado", 999)
		mundo.reset_player(ArenaFinalTeste.ponto(400, 118))
		mundo.player().corpo.spdv = 2.0
		await comandos.frames(50)
	verifica.check(not is_instance_valid(_rei) or _rei.is_queued_for_deletion(), "10 golpes derrotam o gaviao")
	await comandos.frames(5)
	verifica.check(Game.sala.camera_limit.has_area() and not _saida.aberto(),
		"logo depois da vitoria a camera ainda nao mostra a continuacao")
	for i in 200:
		if _arena.ciclo.estado == "liberada":
			break
		await comandos.frames(1)
	verifica.check(_saida.aberto() and not Game.partida.boss_visible and not Game.sala.camera_limit.has_area(),
		"a grade da saida sobe e a camera solta")


func _conclui_a_fase() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase_final"), "saida conclui a fase final e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "VER O FINAL", "fase final leva a cutscene")
	Game.legendas.falas_automaticas = false
