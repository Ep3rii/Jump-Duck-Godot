class_name CapturasCaminho
extends RefCounted
## Capturas da Fase 2 (fase1.tscn, aberta pela tela de fase concluida) e da Fase 3
## (fase2.tscn), com os controles de toque.

var _apoio: ApoioCapturas
var _pato: Player


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _fase1()
	await _fase2_e_toque()
	await _fase2_trechos()


func _fase1() -> void:
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await _apoio.wait_ready()
	await _apoio.quadros_fisica(25)
	await _apoio.shot("15_fase1_chegada_andando")
	await _apoio.quadros_fisica(80)
	await _apoio.shot("15b_fase1_inicio")
	_pato = _apoio.pato()
	for spot in [[Vector2(440, 528), "16_fase1_raposa_buracos"], [Vector2(1650, 464), "17_fase1_carroca"],
			[Vector2(4250, 448), "18_fase1_toca"], [Vector2(4750, 512), "18b_fase1_arvore_oca"],
			[Vector2(6700, 384), "19_fase1_ponte_de_cordas"], [Vector2(7250, 384), "20_fase1_meio_grama_umida"],
			[Vector2(8600, 528), "20b_fase1_lama_funda"], [Vector2(9450, 512), "21_fase1_fim_brejo"]]:
		_pato.position = spot[0]
		await _apoio.frames(45)
		await _apoio.shot(spot[1])
	Game.estado.game_state = "gameover"
	Game.estado.ui_selection = 0
	await _apoio.shot("22_fim_de_jogo")


func _fase2_e_toque() -> void:
	# Fase 3 (fase2.tscn): o brejo
	await _apoio.abrir_sala("fase2")
	await _apoio.frames(30)
	await _apoio.shot("22a_fase2_inicio")
	# controles de toque (celular): soltos e com direita + pulo apertados
	Game.toque.forcar = true
	Game.toque.usando_toque = true
	await _apoio.frames(2)
	await _apoio.shot("22a1_toque_solto")
	var t1 := InputEventScreenTouch.new()
	t1.index = 0
	t1.position = LayoutToque.DPAD_C + Vector2(12, 0)
	t1.pressed = true
	Game.toque._input(t1)
	var t2 := InputEventScreenTouch.new()
	t2.index = 1
	t2.position = LayoutToque.PULO_C
	t2.pressed = true
	Game.toque._input(t2)
	await _apoio.frames(2)
	await _apoio.shot("22a2_toque_apertado")
	Game.toque.forcar = false
	Game.toque.usando_toque = false
	Game.toque.soltar_tudo()


func _fase2_trechos() -> void:
	_pato = _apoio.pato()
	_pato.position = Vector2(824, 438)
	await _apoio.frames(40)
	await _apoio.shot("22b_fase2_boiando")
	_pato.corpo.swim = "dive"
	_pato.position = Vector2(840, 480)
	_pato.corpo.air = 140
	await _apoio.frames(3)
	await _apoio.shot("22c_fase2_mergulhado")
	_pato.corpo.swim = "none"
	for spot in [[Vector2(664, 420), "22c1_fase2_tronco_boiando"], [Vector2(5712, 416), "22d_fase2_ilha_caixa"],
			[Vector2(1100, 438), "22e_fase2_jacare"], [Vector2(1992, 432), "22f_fase2_raizes_mangue"],
			[Vector2(3894, 384), "22f1_fase2_aldeia"], [Vector2(7600, 416), "22f2_fase2_canal"]]:
		_pato.position = spot[0]
		await _apoio.frames(30)
		await _apoio.shot(spot[1])
