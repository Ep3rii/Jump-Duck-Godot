class_name CapturasTutorial
extends RefCounted
## Capturas da cutscene inicial e da Fase 1 (tutorial), ate a tela de fase concluida.

var _apoio: ApoioCapturas
var _pato: Player


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _cutscene_inicial()
	await _olhar_e_celeiro()
	await _placa_e_fala()
	await _trechos()
	await _caixa_e_pausa()
	await _fim_da_fase()


func _cutscene_inicial() -> void:
	Game.estado.game_state = "main"
	Game.start_new_game()
	for i in 300:
		await _apoio.frames(1)
		if not Game.estado.transitioning and Game.sala.room == "cutscene_inicial":
			break
	await _apoio.frames(10)
	var intro := _apoio.arvore.current_scene
	for momento in [[2.5, "06c_intro_passeio"], [5.0, "06c2_intro_cerca"], [9.0, "06d_intro_flor"], [11.8, "06e_intro_sombra"],
			[14.9, "06f_intro_mergulho"], [19.0, "06g_intro_provoca"], [26.5, "06h_intro_torre"],
			[30.4, "06i_intro_guarda_flor"], [33.5, "06j_intro_coragem"]]:
		intro.relogio.t = momento[0]
		await _apoio.shot(momento[1])
	intro.encerrar()
	await _apoio.wait_ready()
	await _apoio.frames(30)
	await _apoio.shot("07_tutorial_inicio")


func _olhar_e_celeiro() -> void:
	_pato = _apoio.pato()
	# olhar para cima e para baixo (segurando a tecla: a camera vai junto)
	_pato.position = Vector2(200, 304)
	await _apoio.quadros_fisica(30)
	Input.action_press("up")
	await _apoio.quadros_fisica(70)
	await _apoio.shot("07b_olhando_cima")
	Input.action_release("up")
	Input.action_press("down")
	await _apoio.quadros_fisica(70)
	await _apoio.shot("07c_olhando_baixo")
	Input.action_release("down")
	await _apoio.quadros_fisica(40)
	# celeiro de fundo (so na fazenda)
	var fundo: FundoFase = _apoio.no("Fundo")
	if fundo.celeiro != FundoFase.SEM_CELEIRO:
		_pato.position = Vector2(fundo.celeiro.x * 16.0 + 48.0, 260)
		await _apoio.frames(60)
		await _apoio.shot("07d_tutorial_celeiro_fundo")


func _placa_e_fala() -> void:
	# placa: perto aparece so a setinha; CIMA abre o texto letra a letra
	_pato.position = Vector2(128, 304)
	await _apoio.quadros_fisica(30)
	await _apoio.shot("07e_placa_setinha")
	_apoio.tecla(KEY_UP, true)  # (a placa le o "just_pressed" no quadro de processo)
	await _apoio.frames(2)
	_apoio.tecla(KEY_UP, false)
	await _apoio.quadros_fisica(90)
	await _apoio.shot("07f_placa_aberta")
	_pato.position = Vector2(200, 304)
	await _apoio.quadros_fisica(30)
	# caixa de texto nova: fala com nome, esperando a tecla (setinha piscando no canto)
	Game.legendas.falas_automaticas = false
	Game.legendas.legendar(["PATO: A PATA SUMIU! PRECISO ACHAR A TORRE DO REI GAVIÃO."])
	await _apoio.frames(90)
	await _apoio.shot("07g_caixa_texto_fala")
	Game.legendas.pular_todas()
	Game.legendas.falas_automaticas = true
	await _apoio.frames(5)


func _trechos() -> void:
	for e in _apoio.arvore.get_nodes_in_group("enemy"):
		e.set_physics_process(false)
	for spot in [[Vector2(360, 304), "08_tutorial_pulo_duplo"], [Vector2(740, 176), "09_tutorial_penhasco_degraus"],
			[Vector2(880, 304), "10_tutorial_feno"], [Vector2(1400, 278), "10b_tutorial_laguinho"],
			[Vector2(1700, 272), "11_tutorial_raposa"],
			[Vector2(1958, 272), "11c_tutorial_caixa_murinho"], [Vector2(2168, 256), "11d_tutorial_caixa_paredao"],
			[Vector2(2452, 272), "11e_tutorial_cercado_raposa"], [Vector2(2780, 272), "11h_tutorial_lombada"],
			[Vector2(3044, 272), "12_tutorial_saida"]]:
		_pato.position = spot[0]
		await _apoio.frames(45)
		await _apoio.shot(spot[1])


func _caixa_e_pausa() -> void:
	# pato carregando a caixa por cima do murinho
	var cx := _apoio.no("Itens/Caixa2")
	_pato.position = Vector2(1988, 272)
	_pato.corpo.xscale = 1
	cx.position = Vector2(2002, 272)
	await _apoio.quadros_fisica(2)
	cx.pick_up(_pato)
	_pato.corpo.carrying = cx
	await _apoio.frames(30)
	await _apoio.shot("11i_tutorial_carregando_caixa")
	_pato.corpo.carrying = null
	cx.drop()
	Game.estado.ui_selection = 1
	Game.estado.game_state = "pause"
	await _apoio.shot("13_pausa")
	Game.estado.game_state = "playing"
	await _apoio.frames(2)


func _fim_da_fase() -> void:
	# fim de fase: a placa com seta, a paisagem ja mudando e o pato saindo sozinho
	var saida_t := _apoio.no("Itens/Saida")
	_pato.position = saida_t.position + Vector2(-60, 0)
	await _apoio.quadros_fisica(60)
	await _apoio.shot("12b_tutorial_paisagem_mudando")
	Game.partida.current_collectibles = 2
	_pato.position = saida_t.position + Vector2(2, 0)
	await _apoio.quadros_fisica(50)
	await _apoio.shot("12c_tutorial_pato_saindo")
	for i in 400:
		await _apoio.frames(1)
		if Game.estado.game_state == "complete":
			break
	await _apoio.frames(60)
	await _apoio.shot("14a_fase_concluida_contando")
	await _apoio.frames(180)
	await _apoio.shot("14_fase_concluida")
