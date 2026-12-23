class_name CapturasEncerramento
extends RefCounted
## Capturas da cutscene final, do laboratorio de mecanicas e da volta aos menus.

var _apoio: ApoioCapturas
var _pato: Player


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _cutscene_final()
	await _laboratorio()
	await _menus_no_fim()


func _cutscene_final() -> void:
	# Cutscene final
	Game.play_ending()
	for i in 300:
		await _apoio.frames(1)
		if not Game.estado.transitioning and Game.sala.room == "cutscene_final":
			break
	await _apoio.frames(20)
	var cs := _apoio.arvore.current_scene
	for moment in [[2.5, "23n_cutscene_chegada"], [4.6, "23o_cutscene_pata_ve"],
			[8.5, "23p_cutscene_encontro"], [13.0, "23q_cutscene_por_do_sol"], [19.8, "23r_cutscene_fim"]]:
		cs.relogio.t = moment[0]
		await _apoio.shot(moment[1])
	cs.relogio.t = RoteiroFinal.DURATION - 0.05
	for i in 300:
		await _apoio.frames(1)
		if not Game.estado.transitioning and Game.sala.room == "menu":
			break
	await _apoio.frames(20)
	await _apoio.shot("23s_creditos_fim")
	Game.estado.credits_after_ending = false


func _laboratorio() -> void:
	# Laboratorio de mecanicas (Fase 4)
	await _apoio.abrir_sala(ListaFases.LABORATORIO)
	await _apoio.frames(20)
	await _apoio.shot("23_lab_caixa_placa_porta")
	_pato = _apoio.pato()
	var cx2 := _apoio.no("Itens/Caixa2")
	_pato.position = Vector2(256, 336)
	_pato.corpo.xscale = 1
	await _apoio.frames(5)
	cx2.pick_up(_pato)
	_pato.corpo.carrying = cx2
	await _apoio.frames(20)
	await _apoio.shot("24_lab_carregando")
	_pato.corpo.carrying = null
	cx2.drop()
	_pato.position = Vector2(470, 288)
	await _apoio.frames(60)
	await _apoio.shot("25_lab_plataforma_agua")


func _menus_no_fim() -> void:
	Game.estado.game_state = "main"
	Game.go_to_menu()
	await _apoio.wait_ready()
	await _apoio.frames(20)  # fim do fade
	Game.estado.game_state = "levels"
	await _apoio.shot("26_fases")
	Game.estado.game_state = "controls"
	await _apoio.shot("27_controles")
