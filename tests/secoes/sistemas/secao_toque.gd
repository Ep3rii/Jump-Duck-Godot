class_name SecaoToque
extends RefCounted
## Controles de toque (toque.gd) e o mapeamento de gamepad.

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _controles: ControlesToque


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _liga_o_modo_toque()
	_botoes()
	await _direcional()
	_toque_no_meio()
	await _pausa_e_teclado()
	await _cutscene_fala_a_fala()
	_gamepad()


func _liga_o_modo_toque() -> void:
	print("-- controles de toque (toque.gd)")
	_controles = Game.toque
	verifica.check(_controles != null, "Game cria os controles de toque")
	_controles.forcar = true
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await mundo.wait_level()
	mundo.reset_player(Vector2(600, 288))
	_toca(0, Vector2(10, 10), true)  # um toque qualquer liga o modo toque
	_toca(0, Vector2(10, 10), false)
	await comandos.frames(2)
	verifica.check(_controles.ativo() and _controles.visible, "jogando com toque: controles aparecem")


func _botoes() -> void:
	_toca(1, LayoutToque.PULO_C, true)
	verifica.check(Input.is_action_pressed("jump"), "botao A aperta pular")
	_toca(1, LayoutToque.PULO_C, false)
	verifica.check(not Input.is_action_pressed("jump"), "soltar o dedo solta pular")

	_toca(2, LayoutToque.PEGA_C, true)
	verifica.check(Input.is_action_pressed("grab") and not Input.is_action_pressed("jump"), "botao B aperta pegar")
	_toca(2, LayoutToque.PEGA_C, false)


func _direcional() -> void:
	_toca(3, LayoutToque.DPAD_C + Vector2(-12, 0), true)
	verifica.check(Input.is_action_pressed("left") and not Input.is_action_pressed("right"), "direcional: esquerda")
	var x0 := mundo.player().position.x
	await comandos.frames(10)
	verifica.check(mundo.player().position.x < x0, "segurando esquerda o pato anda para a esquerda")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(12, 0))
	verifica.check(Input.is_action_pressed("right") and not Input.is_action_pressed("left"),
		"arrastar o dedo para a direita troca a direcao")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(10, -10))
	verifica.check(Input.is_action_pressed("right") and Input.is_action_pressed("up"), "diagonal direita+cima")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(60, 0))
	verifica.check(Input.is_action_pressed("right"), "dedo que escorrega para fora continua no direcional")
	# dois dedos ao mesmo tempo: andar e pular
	_toca(4, LayoutToque.PULO_C + Vector2(3, 2), true)
	verifica.check(Input.is_action_pressed("right") and Input.is_action_pressed("jump"), "dois dedos: andar e pular juntos")
	_toca(4, LayoutToque.PULO_C, false)
	_toca(3, LayoutToque.DPAD_C, false)
	verifica.check(not Input.is_action_pressed("right") and not Input.is_action_pressed("up"), "soltar o direcional solta tudo")


func _toque_no_meio() -> void:
	_toca(5, Vector2(192, 120), true)
	verifica.check(not Input.is_action_pressed("jump") and _controles.dedos.vazio(), "toque no meio da tela nao aperta nada")
	_toca(5, Vector2(192, 120), false)


func _pausa_e_teclado() -> void:
	_toca(6, LayoutToque.PAUSA.get_center(), true)
	await comandos.frames(2)
	verifica.check(Game.estado.game_state == "pause", "botao de pausa pausa o jogo")
	verifica.check(not _controles.visible and not Input.is_action_pressed("pause"), "na pausa os controles somem e nada fica apertado")
	_toca(6, LayoutToque.PAUSA.get_center(), false)
	Game.estado.ui_selection = 0
	await comandos.press_key(KEY_ENTER)
	for i in 4:  # a tecla chega no quadro de PROCESSO (com a maquina ocupada, depois da fisica)
		await arvore.process_frame
	await comandos.frames(2)
	verifica.check(Game.estado.game_state == "playing" and not _controles.usando_toque and not _controles.visible,
		"apertar tecla esconde os controles de toque")
	_toca(0, Vector2(10, 10), true)
	_toca(0, Vector2(10, 10), false)
	await comandos.frames(2)
	verifica.check(_controles.visible, "novo toque mostra os controles de novo")


## Tocar na tela faz o que ESPACO faz (regra do dono): cada toque passa uma fala, sem pular a cena.
func _cutscene_fala_a_fala() -> void:
	Game.start_new_game()
	await mundo.wait_room("cutscene_inicial")
	await comandos.frames(10)
	var relogio: RelogioCutscene = arvore.current_scene.relogio
	relogio.t = 1.0
	for vez in 2:
		var antes := relogio.t
		_toca(0, Vector2(192, 108), true)
		await comandos.frames(4)
		_toca(0, Vector2(192, 108), false)
		await comandos.frames(ControlesToque.MESMO_TOQUE)
		verifica.check(relogio.t > antes + 1.0 and Game.sala.room == "cutscene_inicial",
			"toque %d na cutscene passa uma fala (%.2f -> %.2f s)" % [vez + 1, antes, relogio.t])
	verifica.check(not Input.is_action_pressed("jump"), "e o pulo nao fica apertado")
	await _dois_dedos_uma_fala(relogio)


func _dois_dedos_uma_fala(relogio: RelogioCutscene) -> void:
	relogio.t = 1.0
	_toca(0, Vector2(100, 108), true)
	await comandos.frames(3)
	var depois_do_primeiro := relogio.t
	_toca(1, Vector2(280, 108), true)
	await comandos.frames(4)
	verifica.check(depois_do_primeiro > 2.0 and relogio.t < depois_do_primeiro + 0.2,
		"dois dedos quase juntos passam uma fala so (%.2f -> %.2f s)" % [depois_do_primeiro, relogio.t])
	_toca(0, Vector2(100, 108), false)
	_toca(1, Vector2(280, 108), false)
	await comandos.frames(ControlesToque.MESMO_TOQUE)


func _gamepad() -> void:
	verifica.check(InputMap.action_get_events("jump").any(func(e): return e is InputEventJoypadButton),
		"controle (gamepad): pular mapeado")
	verifica.check(InputMap.action_get_events("left").any(func(e): return e is InputEventJoypadMotion),
		"controle: analogico mapeado")
	_controles.forcar = false
	_controles.usando_toque = false
	_controles.soltar_tudo()


func _toca(idx: int, pos: Vector2, pressed: bool) -> void:
	var ev := InputEventScreenTouch.new()
	ev.index = idx
	ev.position = pos
	ev.pressed = pressed
	Game.toque._input(ev)


func _arrasta(idx: int, pos: Vector2) -> void:
	var ev := InputEventScreenDrag.new()
	ev.index = idx
	ev.position = pos
	Game.toque._input(ev)
