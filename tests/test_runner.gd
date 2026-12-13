extends Node
## Testes automaticos de jogabilidade (rodam sem janela).
##   godot --headless --path . res://tests/test_runner.tscn
## A cena so cria o "Driver" (um no filho da raiz, que sobrevive as trocas de cena)
## e ele joga a fase sozinho, conferindo cada item do PLANO.md.
## Usa arquivos de save/configuracao proprios (nao mexe no save de quem joga).
## Codigo de saida = numero de falhas.

const BlockScene := preload("res://scenes/block.tscn")
const PerigoScene := preload("res://scenes/perigo.tscn")
const VidaScene := preload("res://scenes/vida.tscn")
const Sfx := preload("res://scripts/nucleo/sfx.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")
const CeleiroFundo := preload("res://scripts/cenario/parallax/celeiro_fundo.gd")
const VistaParallax := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const CaixaScene := preload("res://scenes/caixa.tscn")

const TEST_SAVE := "user://test_save.cfg"
const TEST_SETTINGS := "user://test_settings.cfg"
const DEATH_FRAMES := 75
const FIXTURE := "testes/fase_teste"
## Total de check() de uma rodada completa. Se no fim houver menos, alguma secao abortou no meio
## (erro de script dentro de um await, no ausente...) e o resto dela nao rodou: acusa como falha.
## Atualize ao criar ou remover testes.
const ESPERADOS := 751
## Vigia: se um await nunca voltar (teste travado), sai com erro depois deste tempo (s).
const VIGIA_SEGUNDOS := 1500.0

var _fails := 0
var _passes := 0


func _ready() -> void:
	if get_parent() != get_tree().root or name != "Driver":
		var driver := Node.new()
		driver.name = "Driver"
		driver.set_script(get_script())
		driver.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(driver)
		return
	_run.call_deferred()


# ------------------------------------------------------------------ apoio
func check(cond: bool, msg: String) -> void:
	if cond:
		_passes += 1
		print("  ok    ", msg)
	else:
		_fails += 1
		print("  FALHA ", msg)


func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


## Aperta e solta uma tecla. Input.parse_input_event so entrega o evento no proximo quadro de
## PROCESSO (ver _tecla_debug): espera um quadro de processo e um de fisica depois de cada evento,
## para a tecla (e a soltura) ja terem chegado quando a funcao volta.
func press_key(key: Key) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = true
	Input.parse_input_event(ev)
	await get_tree().process_frame
	await frames(1)
	var up := InputEventKey.new()
	up.physical_keycode = key
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame
	await frames(1)


## Tecla de debug (Game._input). Input.parse_input_event so entrega o evento no proximo quadro
## de PROCESSO, e logo depois de carregar uma fase (ou com a maquina ocupada) o Godot roda
## varios quadros de fisica num quadro de processo so: esperar 1 quadro de fisica (press_key)
## nao garante que a tecla ja chegou. Aqui espera os quadros de processo.
func _tecla_debug(key: Key) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = true
	Input.parse_input_event(ev)
	await get_tree().process_frame
	await get_tree().process_frame
	var up := InputEventKey.new()
	up.physical_keycode = key
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame
	await get_tree().process_frame


## Segura uma tecla por n frames.
func hold(key: Key, n: int) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = true
	Input.parse_input_event(ev)
	await frames(n)
	var up := InputEventKey.new()
	up.physical_keycode = key
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame  # a soltura chega no quadro de processo
	await frames(1)


## No da cena atual; se nao existir, conta uma falha (em vez de so um erro no console).
func node(path: String) -> Node:
	var n := get_tree().current_scene.get_node_or_null(path)
	if n == null:
		check(false, "no ausente: " + path)
	return n


func player() -> Player:
	return get_tree().get_first_node_in_group("player") as Player


func raposa() -> Node2D:
	return get_tree().get_first_node_in_group("raposa")


func reset_player(pos: Vector2) -> void:
	var p := player()
	p.position = pos
	p.corpo.spdh = 0.0
	p.corpo.spdv = 0.0
	p.corpo.fall_start_y = -1.0
	p.corpo.player_state = "alive"
	p.corpo.invulnerability_timer = 0
	p.corpo.pulos = 2
	Game.partida.invulnerability_remaining = 0
	Game.partida.player_lives = Game.partida.max_lives


func wait_level() -> void:
	for i in 180:
		await frames(1)
		if Game.estado.in_level and not Game.estado.transitioning and player() != null:
			return
	check(false, "tempo esgotado: a fase nao ficou ativa (sala %s)" % Game.sala.room)


## Encosta o pato na saida da fase e espera ele caminhar ate o portal e sumir (~3 s).
func concluir() -> void:
	var ex: Node2D = get_tree().get_first_node_in_group("exit")
	if ex == null:
		check(false, "fase sem saida (grupo exit): %s" % Game.estado.current_level_name)
		return
	var portal: bool = "portal" in ex and ex.portal != ""
	var lado := -40.0 if ex.global_position.x > 72.0 else 40.0  # portal colado na parede esquerda
	reset_player(ex.global_position + Vector2(lado if portal else 0.0, 0.0))
	for i in 400:
		await frames(1)
		if Game.estado.game_state == "complete":
			return
	check(false, "tempo esgotado: o pato nao concluiu a fase pela saida (%s)" % Game.estado.game_state)


func wait_room(room_name: String) -> void:
	for i in 180:
		await frames(1)
		if Game.sala.room == room_name and not Game.estado.transitioning:
			return
	check(false, "tempo esgotado: a sala %s nao abriu (sala atual %s)" % [room_name, Game.sala.room])


func _vigia() -> void:
	print("== TEMPO ESGOTADO: os testes travaram (%d ok, %d falha(s) ate aqui)" % [_passes, _fails])
	get_tree().quit(255)


func _delete(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


# ------------------------------------------------------------------ testes
func _run() -> void:
	print("== Jump Duck: testes")
	# (process_always: conta o tempo tambem com a arvore pausada)
	get_tree().create_timer(VIGIA_SEGUNDOS, true).timeout.connect(_vigia)
	Game.progresso.save_path = TEST_SAVE
	Game.config.settings_path = TEST_SETTINGS
	# o jogo ja leu as configuracoes do jogador ao abrir (teclas trocadas, por exemplo):
	# os testes sempre usam as teclas de fabrica
	Game.mapa_teclas.teclas_padrao()
	_delete(TEST_SAVE)
	_delete(TEST_SETTINGS)
	# A maior parte dos testes usa a fase de testes (o tutorial antigo do GameMaker).
	var real_levels: Array = Game.fases.lista
	# so um trecho (para depurar): godot ... res://tests/test_runner.tscn -- --so=fase6
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--so="):
			await _rodar_so(a.substr(5), real_levels)
			return
	Game.fases.lista = [{"id": FIXTURE, "name": "TUTORIAL"}]
	Game.progresso.carregar()
	await frames(5)

	print("-- sons sintetizados")
	var all_sfx := true
	for s: String in ["jump", "flower", "stomp", "hurt", "death", "checkpoint", "life",
			"complete", "select", "confirm", "denied", "key", "unlock", "screech", "swoop", "wind", "crack", "fall"]:
		all_sfx = all_sfx and Sfx.get_stream(s).data.size() > 1000
	check(all_sfx, "todos os efeitos geram audio")
	check(AudioServer.get_bus_index("Music") >= 0 and AudioServer.get_bus_index("SFX") >= 0,
		"buses Music e SFX criados")

	print("-- registro estruturado e pontuacao (modulos de scripts/nucleo/game)")
	check(Registro.formatar("info", "fase_concluida", {"fase": "fase1"})
		== "[info] fase_concluida {\"fase\":\"fase1\"}" and Registro.formatar("aviso", "x", {}) == "[aviso] x",
		"registro: nivel, evento e campos em JSON numa linha")
	var rapida := Pontuacao.resultado_fase("f", 30.0, 3, 3)
	var media := Pontuacao.resultado_fase("f", 165.0, 0, 3)
	check(rapida["score"] == 100 and media["time_points"] == 25 and media["collectible_points"] == 0
		and Pontuacao.resultado_fase("f", 400.0, 1, 2)["score"] == 25,
		"pontuacao: 50 pelo tempo (cai de 30 s a 300 s) + 50 pelas flores")
	check(Pontuacao.total([rapida, media]) == 125 and Pontuacao.stars_for(90) == 3
		and Pontuacao.stars_for(89) == 2 and Pontuacao.stars_for(59) == 1,
		"pontuacao: total da partida e estrelas")

	print("-- menu sem progresso")
	check(not Game.progresso.tem_progresso(), "save novo: sem progresso")
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	check(labels == ["JOGAR", "OPÇÕES", "SAIR"],
		"instalacao nova: so JOGAR, OPÇÕES e SAIR (%s)" % [labels])

	print("-- jogo novo: cutscene inicial e depois a primeira fase")
	Game.start_new_game()
	await frames(3)
	check(Game.estado.transitioning and get_tree().paused, "fade: tudo pausado durante a troca")
	await wait_room("cutscene_inicial")
	await frames(5)
	for i in 4:  # o relogio da cutscene anda no quadro de PROCESSO (com a maquina ocupada, depois da fisica)
		await get_tree().process_frame
	var intro: Node2D = get_tree().current_scene
	check(Game.estado.game_state == "cutscene" and not Game.estado.in_level and intro.relogio.t > 0.0, "jogo novo abre a cutscene inicial")
	check(RoteiroInicial.DURATION >= 34.0, "cutscene inicial com ritmo calmo (~35 s)")
	check(CenarioFazendaCutscene.CERCA_N >= 3 and CenarioFazendaCutscene.CERCA_X + CenarioFazendaCutscene.CERCA_N * 16.0 <= 300.0,
		"cerca da intro inteira (um mourao a cada 16 px) e antes da arvore")
	intro.relogio.t = RoteiroInicial.T_ENTREGA + 1.5
	await frames(2)
	check(intro.flor.posicao() != null and intro.flor.posicao().distance_to(intro.pata.posicao() + Vector2(-7, -7)) < 1.0,
		"o pato da a flor para a Pata")
	intro.relogio.t = RoteiroInicial.T_AGARRA + 0.3
	await frames(2)
	check(intro.pata.posicao().distance_to(intro.rei.posicao() + ReiGaviaoCutsceneInicial.GARRAS) < 1.0 and intro.pato.animacao() == "look_up",
		"o Rei Gaviao agarra a Pata e o pato leva um susto")
	intro.relogio.t = RoteiroInicial.T_PAIRA + 2.0
	await frames(2)
	check(intro.flor.posicao() != null and intro.flor.posicao().y == RoteiroInicial.FLOOR_Y, "a flor caiu no chao")
	intro.relogio.t = RoteiroInicial.T_CORAGEM + 1.0
	await frames(2)
	check(intro.pato.animacao() == "coragem" and intro.pato.sprite.sprite_frames.get_frame_count("coragem") == 16,
		"o pato toma coragem (animacao de 16 quadros)")
	await press_key(KEY_ENTER)
	await wait_level()
	check(Game.estado.in_level and not Game.estado.transitioning, "fase ativa depois do fade")
	check(Game.estado.current_level_name == FIXTURE, "nome da fase vem da cena")
	check(Game.partida.total_collectibles == 3, "3 flores contadas pela fase (veio %d)" % Game.partida.total_collectibles)
	check(not get_tree().paused, "arvore nao pausada jogando")
	await frames(30)
	check(Game.partida.level_elapsed_seconds > 0.3, "cronometro andando")

	print("-- pausa real")
	await press_key(KEY_ESCAPE)
	check(Game.estado.game_state == "pause", "ESC pausa a fase")
	check(get_tree().paused, "arvore pausada")
	check(Game.layout_menus.atual().map(func(r): return r["label"]).has("RECOMEÇAR"),
		"pausa tem REINICIAR FASE")
	var p_pos := player().position
	var r_pos := raposa().position
	var t := Game.partida.level_elapsed_seconds
	await frames(30)
	check(raposa().position == r_pos, "raposa parada na pausa")
	check(player().position == p_pos, "jogador parado na pausa")
	check(is_equal_approx(Game.partida.level_elapsed_seconds, t), "cronometro parado na pausa")

	print("-- despausar com ESPACO nao pula")
	Game.estado.ui_selection = 0  # CONTINUAR
	var y0 := player().position.y
	await press_key(KEY_SPACE)
	check(Game.estado.game_state == "playing", "ESPACO em CONTINUAR volta ao jogo")
	await frames(10)
	check(player().position.y == y0, "pato continua no chao (y %.1f -> %.1f)" % [y0, player().position.y])
	await press_key(KEY_SPACE)
	await frames(3)
	check(player().position.y < y0, "ESPACO depois disso pula normalmente")
	await frames(60)

	print("-- dano nao congela no ar e tem recuo")
	reset_player(Vector2(200, 560))
	await frames(1)
	var x_before := player().position.x
	player().dano.tomar_dano(x_before - 10.0)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "perdeu 1 vida")
	await frames(15)
	check(player().position.x > x_before, "recuo para longe da fonte do dano")
	await frames(40)
	check(player().position.y == 624.0, "caiu ate o chao durante o dano (y=%.1f)" % player().position.y)
	check(player().corpo.player_state == "alive", "voltou ao estado normal")

	print("-- dano de queda e pulo duplo")
	reset_player(Vector2(100, 470))  # queda livre de 154 px
	await frames(90)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "queda de 154 px machuca")
	reset_player(Vector2(100, 494))  # cai 80, pulo duplo, cai mais ~80
	for i in 200:
		await frames(1)
		if player().position.y >= 574.0:
			break
	await press_key(KEY_SPACE)
	await frames(90)
	check(Game.partida.player_lives == Game.partida.max_lives, "pulo duplo no meio da queda evita o dano")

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
	get_tree().current_scene.add_child(layer)
	for cx in range(10, 16):
		layer.set_cell(Vector2i(cx, 25), 0, Vector2i.ZERO)  # chao em y = 400
	reset_player(Vector2(200, 370))
	await frames(60)
	check(player().position.y == 400.0, "pousa em cima do tile solido (y=%.1f)" % player().position.y)
	layer.queue_free()
	await frames(1)

	print("-- vida extra")
	reset_player(Vector2(29, 624))
	var vida := VidaScene.instantiate()
	vida.position = Vector2(200, 624)
	get_tree().current_scene.add_child(vida)
	player().position = Vector2(200, 624)
	await frames(3)
	check(is_instance_valid(vida) and not vida.is_queued_for_deletion(), "com vida cheia o coracao fica")
	player().position = Vector2(29, 624)
	Game.partida.player_lives = 2
	await frames(2)
	player().position = Vector2(200, 624)
	await frames(3)
	check(Game.partida.player_lives == 3, "coracao devolve 1 vida")
	check(not is_instance_valid(vida) or vida.is_queued_for_deletion(), "coracao some ao ser pego")

	print("-- checkpoint e perigo")
	reset_player(Vector2(29, 624))
	check(not Game.partida.has_checkpoint, "comeca sem checkpoint")
	player().position = Vector2(960, 352)
	await frames(3)
	check(Game.partida.has_checkpoint and Game.partida.checkpoint_pos == Vector2(960, 352), "passar no checkpoint ativa")
	var hz := PerigoScene.instantiate()
	hz.position = Vector2(300, 624)  # 300..348 x 608..624, em cima do chao
	hz.tiles_w = 3
	get_tree().current_scene.add_child(hz)
	reset_player(Vector2(320, 624))
	await frames(3)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "perigo custa 1 vida")
	check(player().position.distance_to(Vector2(960, 352)) < 4.0,
		"perigo leva ao checkpoint (%s)" % [player().position])
	hz.queue_free()
	await frames(1)

	print("-- checkpoint invisivel: pego uma vez so, vale o ultimo")
	var cp_a: Node2D = null
	for c in get_tree().get_nodes_in_group("checkpoint"):
		if (c as Node2D).position == Vector2(960, 352):
			cp_a = c
	check(cp_a != null and cp_a.pego and cp_a.get_child_count() == 0 and cp_a.get_mask() == Rect2(954, 328, 12, 24),
		"o checkpoint A foi pego, nao tem bandeira nem filhos e toca na mesma area de antes")
	var cp_b: Node2D = load("res://scenes/checkpoint.tscn").instantiate()
	cp_b.position = Vector2(200, 624)
	get_tree().current_scene.add_child(cp_b)
	player().position = Vector2(200, 624)
	await frames(3)
	check(cp_b.pego and Game.partida.checkpoint_pos == Vector2(200, 624), "passar no checkpoint B: ele vira o ponto de volta")
	player().position = Vector2(960, 352)  # voltando ate A
	await frames(3)
	check(cp_a.pego and Game.partida.checkpoint_pos == Vector2(200, 624),
		"voltar ao checkpoint A nao o reativa: vale o ultimo pego (%s)" % [Game.partida.checkpoint_pos])
	Game.partida.checkpoint_pos = Vector2.ZERO
	player().position = Vector2(29, 624)
	await frames(2)
	player().position = Vector2(200, 624)  # passar de novo pelo B
	await frames(3)
	check(Game.partida.checkpoint_pos == Vector2.ZERO and not cp_b.activate(),
		"passar de novo por um checkpoint ja pego nao chama set_checkpoint")
	Game.partida.checkpoint_pos = Vector2(960, 352)
	cp_b.queue_free()
	await frames(1)

	print("-- raposa: parede, beirada, encostar e pisao")
	var fox := raposa()
	reset_player(Vector2(29, 624))
	fox.position = Vector2(1440, 480)
	fox.start_x = 1440.0
	fox.dir = -1
	var wall := BlockScene.instantiate()
	wall.position = Vector2(1380, 480.0)  # parede de 1380 a 1396
	wall.tiles_w = 1
	wall.tiles_h = 2
	get_tree().current_scene.add_child(wall)
	var fox_min := 9999.0
	for i in 200:
		await frames(1)
		fox_min = minf(fox_min, fox.position.x)
	check(fox_min - 8.0 >= 1396.0 and fox_min - 8.0 <= 1398.0,
		"vira encostando na parede (menor x=%.1f)" % fox_min)
	check(fox.position.x > fox_min, "depois de virar volta a andar")
	wall.queue_free()
	fox.position = Vector2(992, 576)  # plataforma de 976 a 1008
	fox.start_x = 992.0
	var min_x := 9999.0
	var max_x := -9999.0
	for i in 300:
		await frames(1)
		min_x = minf(min_x, fox.position.x)
		max_x = maxf(max_x, fox.position.x)
	check(min_x >= 976.0 - 10.0 and max_x <= 1008.0 + 10.0 and max_x - min_x > 4.0,
		"nao sai da plataforma (%.1f..%.1f)" % [min_x, max_x])

	fox.position = Vector2(1440, 480)
	fox.start_x = 1440.0
	fox.dir = -1  # andando na direcao do pato
	reset_player(Vector2(1420, 480))
	await frames(40)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "encostar de lado machuca")
	check(fox.derrota_inicio() >= 0, "raposa tem os 16 quadros de derrota na tira")
	reset_player(Vector2(fox.position.x, 440))
	player().corpo.spdv = 3.0
	await frames(8)
	check(not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado, "pisao derrota a raposa")
	check(player().corpo.spdv < 0.0 or player().position.y < 440.0, "pato quica depois do pisao")
	check(Game.partida.player_lives == Game.partida.max_lives, "pisao nao machuca")

	print("-- flores nao concluem; a saida conclui (D4)")
	reset_player(Vector2(29, 624))
	for f in get_tree().get_nodes_in_group("flor"):
		player().position = f.position
		await frames(2)
	await frames(2)
	check(Game.partida.current_collectibles == 3, "3 flores coletadas")
	check(Game.estado.game_state == "playing", "pegar as flores nao conclui a fase")
	await concluir()
	check(Game.estado.game_state == "complete", "encostar na saida conclui a fase")
	check(get_tree().paused, "tela de fase concluida pausa a fase")
	check(Game.partida.level_history.size() == 1, "resultado registrado")
	var score: int = Game.partida.level_history[0]["score"]
	check(score >= 50 and score <= 100, "pontuacao da fase entre 50 e 100 (veio %d)" % score)
	check(Game.layout_menus.atual().size() == 2, "ultima fase: sem botao PROXIMA FASE")

	print("-- progresso salvo")
	check(Game.partida.last_result_is_record, "primeiro resultado e recorde")
	check(Game.progresso.best.has(FIXTURE) and Game.progresso.best[FIXTURE]["score"] == score,
		"recorde da fase guardado")
	check(FileAccess.file_exists(TEST_SAVE), "arquivo de save gravado")
	var saved_best: Dictionary = Game.progresso.best.duplicate(true)
	Game.progresso.best = {}
	Game.progresso.carregar()
	check(Game.progresso.best == saved_best, "save carregado de volta igual")
	check(Game.progresso.tem_progresso(), "agora ha progresso")

	Game.acoes_menu.executar("JOGAR DE NOVO")
	await wait_level()
	check(Game.estado.in_level and Game.estado.game_state == "playing", "JOGAR NOVAMENTE recomeca a fase")
	check(Game.partida.level_history.size() == 0, "resultado anterior descartado da partida")
	check(Game.partida.current_collectibles == 0 and Game.partida.total_collectibles == 3, "flores zeradas")
	check(not Game.partida.has_checkpoint, "checkpoint zerado ao recomecar")
	await concluir()
	check(not Game.partida.last_result_is_record, "resultado pior nao e recorde")
	check(Game.progresso.best[FIXTURE]["score"] == score, "recorde mantido")
	Game.acoes_menu.executar("JOGAR DE NOVO")
	await wait_level()

	print("-- morte e fim de jogo (D3)")
	Game.partida.player_lives = 1
	player().corpo.invulnerability_timer = 0
	player().dano.tomar_dano()
	await frames(DEATH_FRAMES)
	check(Game.estado.game_state == "gameover", "sem vidas -> FIM DE JOGO")
	check(get_tree().paused, "fim de jogo pausa a fase")
	Game.acoes_menu.executar("TENTAR DE NOVO")
	await wait_level()
	check(Game.estado.current_level_name == FIXTURE, "TENTAR NOVAMENTE fica na mesma fase")
	check(Game.partida.player_lives == Game.partida.max_lives and Game.estado.game_state == "playing", "com vidas cheias")

	print("-- teclas de debug")
	await _tecla_debug(KEY_F1)
	check(Game.partida.debug_invincible, "F1 liga invencivel")
	var lives := Game.partida.player_lives
	player().dano.tomar_dano()
	check(Game.partida.player_lives == lives, "invencivel nao perde vida")
	await _tecla_debug(KEY_F1)
	check(not Game.partida.debug_invincible, "F1 de novo desliga")
	await _tecla_debug(KEY_F4)
	check(Game.estado.game_state == "complete", "F4 conclui a fase")

	await _test_mechanics()
	await _test_arena()
	await _test_toque()
	await _test_olhar()
	await _test_fazenda()
	await _test_teclas()
	await _test_flores_no_chao()
	await _test_derrota_inimigos()

	print("-- menus")
	Game.go_to_menu()
	await wait_room("menu")
	check(not Game.estado.in_level and not get_tree().paused, "menu: fora da fase e sem pausa")
	labels = Game.layout_menus.atual().map(func(r): return r["label"])
	check(labels == ["CONTINUAR", "NOVO JOGO", "OPÇÕES", "SAIR"],
		"com progresso: CONTINUAR e NOVO JOGO, sem FASES antes de zerar (%s)" % [labels])
	# NOVO JOGO pede confirmacao; NAO (ou ESC) volta sem apagar nada
	Game.acoes_menu.executar("NOVO JOGO")
	check(Game.estado.game_state == "confirmar_novo" and Game.estado.ui_selection == 0
		and Game.layout_menus.atual()[0]["label"] == "NÃO", "NOVO JOGO pergunta antes de apagar (NÃO selecionado)")
	await press_key(KEY_ESCAPE)
	check(Game.estado.game_state == "main" and Game.estado.ui_selection == 1 and Game.progresso.tem_progresso(), "ESC: volta ao menu, nada apagado")
	Game.acoes_menu.executar("NOVO JOGO")
	Game.acoes_menu.executar("NÃO")
	check(Game.estado.game_state == "main" and Game.progresso.tem_progresso(), "NÃO: volta ao menu, nada apagado")
	var best_salvo: Dictionary = Game.progresso.best.duplicate(true)
	var liberadas := Game.progresso.unlocked_count
	Game.acoes_menu.executar("NOVO JOGO")
	Game.acoes_menu.executar("SIM")
	check(not Game.progresso.tem_progresso() and not Game.progresso.zerado, "SIM: progresso apagado")
	await wait_room("cutscene_inicial")
	check(Game.sala.room == "cutscene_inicial", "NOVO JOGO comeca pela cutscene inicial")
	var cfg_novo := ConfigFile.new()
	cfg_novo.load(Game.progresso.save_path)
	check(cfg_novo.get_value("progress", "unlocked", 0) == 1 and (cfg_novo.get_value("progress", "best", {}) as Dictionary).is_empty(),
		"o save tambem foi zerado")
	Game.go_to_menu()
	await wait_room("menu")
	Game.progresso.best = best_salvo
	Game.progresso.unlocked_count = liberadas
	Game.progresso.salvar()
	# FASES so depois de zerar o jogo
	Game.progresso.zerado = true
	labels = Game.layout_menus.atual().map(func(r): return r["label"])
	check(labels == ["CONTINUAR", "NOVO JOGO", "FASES", "OPÇÕES", "SAIR"], "depois de zerar aparece FASES (%s)" % [labels])
	Game.acoes_menu.executar("FASES")
	check(Game.estado.game_state == "levels", "FASES abre a selecao")
	var lv: Array = Game.layout_menus.atual()
	var extra := 1 if OS.is_debug_build() else 0  # LABORATÓRIO
	check(lv.size() == Game.fases.lista.size() + 1 + extra and lv[0]["label"] == "TUTORIAL",
		"lista de fases (+ laboratorio em debug) + VOLTAR")
	Game.acoes_menu.voltar()
	check(Game.estado.game_state == "main", "ESC na selecao volta ao menu")
	Game.acoes_menu.executar("OPÇÕES")
	check(Game.layout_menus.atual().map(func(r): return r["label"]) == ["TELA", "TAMANHO", "MÚSICA", "SONS",
		"CONTROLES", "CRÉDITOS", "VOLTAR"], "OPÇÕES: ajustes, CONTROLES, CRÉDITOS e VOLTAR")
	Game.acoes_menu.executar("CONTROLES")
	check(Game.estado.game_state == "controls", "CONTROLES abre pelas configuracoes")
	Game.acoes_menu.voltar()
	check(Game.estado.game_state == "settings" and Game.estado.ui_selection == 4, "ESC em controles volta as configuracoes")
	var music_before := Game.config.music_volume
	Game.config.ajustar(2, -1)
	check(Game.config.music_volume == music_before - 1, "volume da musica ajustavel")
	check(Game.config.sfx_volume == 8, "volume dos efeitos separado")
	Game.acoes_menu.executar("CRÉDITOS")
	check(Game.estado.game_state == "credits", "CRÉDITOS abre pelas opcoes")
	Game.acoes_menu.voltar()
	check(Game.estado.game_state == "settings" and Game.estado.ui_selection == 5, "ESC nos creditos volta as opcoes")
	Game.acoes_menu.voltar()
	check(Game.estado.game_state == "main", "ESC nas opcoes volta ao menu")
	# a fase atual e a primeira (indice 0, a fazenda): CONTINUAR passa pela cutscene inicial
	Game.acoes_menu.executar("CONTINUAR")
	await wait_room("cutscene_inicial")
	check(Game.estado.game_state == "cutscene" and not Game.estado.in_level, "CONTINUAR na fase 1 abre a cutscene inicial")
	await frames(10)
	get_tree().current_scene.relogio.t = 1.0  # (so pula depois de 0,5 s de cutscene)
	await press_key(KEY_ENTER)  # pula a cutscene
	await wait_level()
	check(Game.estado.in_level and Game.estado.current_level_name == FIXTURE, "CONTINUAR entra na fase depois da cutscene")
	Game.go_to_menu()
	await wait_room("menu")

	# Fases de verdade (tutorial e fase 1), com save zerado.
	Game.fases.lista = real_levels
	_delete(TEST_SAVE)
	Game.progresso.carregar()
	Game.partida.debug_invincible = false  # (nenhum teste anterior pode deixar o pato invencivel)
	await _test_levels()
	await _test_cutscene_sempre()
	await _test_fim_de_fase()
	await _test_migracao()

	_delete(TEST_SAVE)
	_delete(TEST_SETTINGS)
	check(_passes + _fails >= ESPERADOS,
		"todas as secoes rodaram ate o fim (%d de %d checks)" % [_passes + _fails, ESPERADOS])
	print("== %d ok, %d falha(s)" % [_passes, _fails])
	print("== FIM")
	get_tree().quit(mini(_fails, 255))


## Roda so um trecho da bateria (as fases seguem encadeadas ate o fim, como na rodada inteira).
## Nao confere ESPERADOS. Nomes: tutorial, fase1..fase8, fase_final, fazenda, olhar, flores,
## fim, mecanicas, arena.
func _rodar_so(nome: String, real_levels: Array) -> void:
	print("-- so o trecho: ", nome)
	Game.fases.lista = real_levels
	Game.progresso.carregar()
	if nome != "tutorial":
		Game.progresso.unlocked_count = Game.fases.lista.size()
	Game.partida.debug_invincible = false
	await frames(5)
	var testes := {"tutorial": _test_levels, "fase2": _test_fase2, "fase3": _test_fase3,
		"fase4": _test_fase4, "fase5": _test_fase5, "fase6": _test_fase6, "fase7": _test_fase7,
		"fase8": _test_fase8, "fase_final": _test_fase_final, "fazenda": _test_fazenda,
		"olhar": _test_olhar, "flores": _test_flores_no_chao, "fim": _test_fim_de_fase,
		"mecanicas": _test_mechanics, "arena": _test_arena}
	var idx := Game.fases.indice(nome)
	if nome != "tutorial" and idx >= 0:
		Game.play_level(idx)
		await wait_level()
	if testes.has(nome):
		await (testes[nome] as Callable).call()
	elif nome == "fase1":
		await _test_fase1()

	_delete(TEST_SAVE)
	_delete(TEST_SETTINGS)
	print("== %d ok, %d falha(s)" % [_passes, _fails])
	print("== FIM")
	get_tree().quit(mini(_fails, 255))


# -------------------------------------------------- fases do jogo
func key_event(key: Key, pressed: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = pressed
	Input.parse_input_event(ev)


## Joga n frames segurando 'hold' e dando toques em 'taps' ({frame: tecla}).
func play(n: int, hold_keys: Array = [], taps := {}) -> void:
	for k in hold_keys:
		key_event(k, true)
	for i in n:
		if taps.has(i):
			key_event(taps[i], true)
		await frames(1)
		if taps.has(i):
			key_event(taps[i], false)
	for k in hold_keys:
		key_event(k, false)
	await get_tree().process_frame  # a soltura chega no quadro de processo
	await frames(2)


## Corre para a direita dando pulo duplo (2 toques de ESPACO).
func double_jump_right(n := 70) -> void:
	await play(n, [KEY_RIGHT], {2: KEY_SPACE, 18: KEY_SPACE})


func _test_levels() -> void:
	print("-- tutorial (fazenda)")
	Game.play_level(0)
	await wait_level()
	check(Game.estado.current_level_name == "tutorial", "JOGAR comeca pelo tutorial")
	check(Game.partida.total_collectibles == 8, "fazenda longa com 8 flores (veio %d)" % Game.partida.total_collectibles)
	check(Game.sala.room_width >= 5000, "fazenda bem mais longa (%d px)" % Game.sala.room_width)
	var placas := get_tree().get_nodes_in_group("dica")
	check(placas.size() == 10, "poucas placas: 2 de historia e 1 por mecanica nova (%d)" % placas.size())
	var de_historia := placas.filter(func(d): return "REI GAVIÃO" in d.texto or "FAZENDA" in d.texto)
	check(de_historia.size() >= 2, "algumas placas contam a historia (%d)" % de_historia.size())
	check(placas.all(func(d): return not ("CHAVE" in d.texto or "PORTA" in d.texto)),
		"a fazenda nao fala de chave nem de porta (isso e so da torre)")
	var cena0 := get_tree().current_scene
	var sem_torre := true
	for n in cena0.find_children("*", "Node2D", true, false):
		var sp: String = n.scene_file_path
		if sp.ends_with("placa.tscn") or sp.ends_with("porta.tscn") or sp.ends_with("chave.tscn"):
			sem_torre = false
	check(sem_torre, "fazenda sem placa de pressao, porta ou chave")

	print("-- cenario na escala do pato, parallax e luz (ceu aberto)")
	var spr = load("res://scripts/nucleo/sprites.gd")
	for peca in ["cenario/arvore_copa", "cenario/arvore_tronco", "cenario/arvore_jovem_copa",
			"cenario/arbusto", "cenario/cerca", "cenario/celeiro", "cenario/moinho_corpo",
			"cenario/moinho_pas", "fundo/montanhas", "fundo/colinas_longe", "fundo/colinas_perto",
			"fundo/torre_longe", "fundo/torre_media", "fundo/torre_perto", "fundo/parede",
			"fundo/janela", "fundo/tocha", "fundo/coluna", "fundo/sol", "fundo/lua"]:
		var tex: Texture2D = spr.art(peca)
		check(tex != null and tex.get_width() > 0 and tex.get_height() > 0,
			"%s existe (16x16, 1 pixel do arquivo = 1 pixel do jogo)" % peca)
	# o pato e pequeno e o cenario e grande: alturas em "patos" (16 px)
	check(spr.art_size("cenario/arvore_copa").y >= 16.0 * 6.0, "arvore tem 6 patos ou mais de altura")
	check(spr.art_size("cenario/celeiro").y >= 16.0 * 6.0, "celeiro tem 6 patos ou mais de altura")
	check(spr.art_size("cenario/moinho_corpo").y >= 16.0 * 7.0, "moinho tem 7 patos ou mais de altura")
	check(spr.art_size("cenario/cerca", 3) == Vector2(16, 24), "cerca: 1 bloco de largura e 1,5 pato de altura")
	var par0: Node = node("Parallax")
	check(par0.hora == 0 and par0.cenario == 0, "tutorial: manha, ceu aberto")
	check(node("Sombras") != null and node("Luz") != null, "fase cria as sombras e a luz")
	check(node("Luz").ambiente() == Color.WHITE and not node("Luz").get_child(0).visible,
		"de dia a luz ambiente e branca e a pelicula fica desligada")
	check(not par0.usa_luzes() and par0.luzes().is_empty(), "ao ar livre nao ha fontes de luz")
	check(player().is_in_group("sombra"), "o pato faz sombra")
	var som: Node2D = node("Sombras")
	som._snap = load("res://scripts/nucleo/solids.gd").snapshot(get_tree())
	var chao_y: float = som.chao_abaixo(player().position.x, player().position.y - 2.0, [player()])
	check(absf(chao_y - player().position.y) <= 1.0, "sombra do pato cai no chao embaixo dele (y %.0f)" % chao_y)
	check(som.chao_abaixo(player().position.x, player().position.y - 300.0, []) < 0.0,
		"muito alto nao ha sombra")
	var decos := get_tree().get_nodes_in_group("sombra_cenario")
	check(decos.size() >= 4, "arvores, moinho e arbustos fazem sombra no chao (%d)" % decos.size())
	# o celeiro do tutorial e de fundo (parallax), pontual, num trecho limpo da fase
	check(get_tree().current_scene.get_node_or_null("Decoracao/Celeiro") == null,"tutorial sem celeiro no plano do jogo")
	var cel: Array = par0.celeiro_lugar()
	check(cel.size() == 2 and cel[0] > 0.0 and cel[0] < float(Game.sala.room_width),
		"tutorial ganha o celeiro de fundo no parallax (%s)" % [cel])
	check(CeleiroFundo.na_arena(500.0, 100.0, [[550.0, 700.0]])
		and not CeleiroFundo.na_arena(300.0, 100.0, [[550.0, 700.0]]),
		"celeiro de fundo nunca aparece com a camera presa na arena do chefe")
	var faixa: Rect2 = node("Decoracao/Moinho").sombra_chao()
	check(faixa.size.x > 40.0 and faixa.get_center().x > node("Decoracao/Moinho").position.x,
		"sombra do moinho cai para a direita (luz da esquerda)")
	# as camadas de longe andam mais devagar que as de perto
	check(CamadasMorro.MONTANHAS[1] < CamadasMorro.COLINAS_LONGE[1]
		and CamadasMorro.COLINAS_LONGE[1] < CamadasMorro.COLINAS_PERTO[1] and CamadasMorro.COLINAS_PERTO[1] < 1.0, "parallax: montanhas < colinas de longe < colinas de perto < mundo")
	var altura_sala := float(Game.sala.room_height)
	var base_baixo: float = VistaParallax.base_da_camada_em(144.0, 216.0, altura_sala, 0.3, 54.0)
	var base_alto: float = VistaParallax.base_da_camada_em(44.0, 216.0, altura_sala, 0.3, 54.0)
	check(base_alto - 44.0 > base_baixo - 144.0, "camera sobe: a camada desce na tela (parallax vertical)")

	print("-- tileset de grama novo (auto-tile com variacoes)")
	var terreno: TileMapLayer = node("Terreno")
	var used := {}
	for c in terreno.get_used_cells():
		var a := terreno.get_cell_atlas_coords(c)
		used[a.y * 4 + a.x] = true
	check(used.has(5) and (used.has(16) or used.has(17) or used.has(18) or used.has(19)),
		"topos com variacoes (%s)" % [used.keys()])
	check(used.has(20) or used.has(21) or used.has(22) or used.has(23), "terra com variacoes")
	check(used.has(11) or used.has(24), "canto interno no pe dos degraus")

	print("-- arte nova do pato (parado, pulo: subida, apice, queda)")
	reset_player(Vector2(150, 304))
	await frames(5)
	var art: AnimatedSprite2D = player().get_node("Arte")
	check(art.visible and art.animation == "idle", "parado: arte nova")
	var anims := {}
	key_event(KEY_SPACE, true)
	for i in 70:
		await frames(1)
		if i == 2:
			key_event(KEY_SPACE, false)
		anims[player().arte.anim] = art.visible
	check(anims.has("jump") and anims.has("apex") and anims.has("fall"),
		"um pulo passa por subida, apice e queda (%s)" % [anims.keys()])
	check(anims.values().all(func(v): return v), "todas com a arte nova")
	# cada tira do pato (ART_ANIMS, EXTRA_ANIMS e o mergulho) existe e entrou no sprite com 16
	# quadros: sem o PNG a animacao some calada e o pato usa a reserva
	var tiras: Dictionary = ArtePato.ART_ANIMS.duplicate()
	tiras.merge(ArtePato.EXTRA_ANIMS)
	tiras["dive"] = ArtePato.DIVE_ANIM
	for k: String in tiras:
		var png: String = tiras[k][0]
		check(ResourceLoader.exists(png), "pato/%s: %s existe" % [k, png.get_file()])
		check(art.sprite_frames.has_animation(k) and art.sprite_frames.get_frame_count(k) == 16,
			"pato/%s registrada no sprite com 16 quadros" % k)
	reset_player(Vector2(150, 304))
	await frames(5)
	player().dano.tomar_dano(140.0)
	await frames(2)
	check(art.visible and art.animation == "hurt", "dano: arte nova")
	await frames(40)
	print("-- placa: setinha perto, CIMA abre e fecha o texto")
	var dica2: Node = node("Dicas/Dica1")
	reset_player(Vector2(160, 304))
	await frames(20)
	check(not dica2.perto and not dica2.is_showing(), "longe da placa nada aparece")
	reset_player(Vector2(128, 304))
	await frames(20)
	check(dica2.perto and not dica2.is_showing() and dica2._icone_t > 0.0,
		"bem perto aparece so a setinha de ler (o texto nao abre sozinho)")
	await press_key(KEY_UP)
	await frames(20)
	check(dica2.aberta and dica2.is_showing(), "CIMA abre o texto da placa")
	check(MolduraCaixa.tema_da_cena(get_tree()) == MolduraCaixa.MADEIRA, "na fazenda a caixa de texto e de madeira")
	check(player().arte.sprite.animation != "look_up", "perto da placa CIMA nao vira olhar")
	await frames(120)
	check(dica2._letras >= 1.0 and int(dica2._letras) == MaquinaEscrever.total_letras(dica2._lines()),
		"o texto e escrito letra a letra ate o fim (%d)" % int(dica2._letras))
	await press_key(KEY_UP)
	await frames(20)
	check(not dica2.aberta and not dica2.is_showing(), "CIMA de novo fecha")
	await press_key(KEY_UP)
	await frames(10)
	reset_player(Vector2(200, 304))
	await frames(2)
	check(not dica2.perto and not dica2.aberta and dica2._icone_t == 0.0, "se afastar fecha a placa e apaga a setinha")
	await frames(20)
	check(not dica2.is_showing(), "o balao some depois de se afastar")

	# murinho de 1 tile: um pulo simples basta (o pulo simples sobe ate 30 px)
	reset_player(Vector2(290, 304))
	await play(45, [KEY_RIGHT], {2: KEY_SPACE})
	check(player().position.x > 352.0, "pulo simples passa o murinho (x=%.0f)" % player().position.x)

	# muro de 3 tiles: pulo simples nao passa, pulo duplo sim
	reset_player(Vector2(380, 304))
	await play(60, [KEY_RIGHT], {2: KEY_SPACE})
	check(player().position.x < 416.0, "pulo simples nao sobe 3 tiles (x=%.0f)" % player().position.x)
	reset_player(Vector2(380, 304))
	await double_jump_right(60)
	check(player().position.y == 256.0 and player().position.x > 416.0,
		"pulo duplo sobe 3 tiles (%s)" % [player().position])

	# penhasco: pular machuca, descer pelo cipo nao
	reset_player(Vector2(760, 176))
	await play(80, [KEY_RIGHT])
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "pular do penhasco machuca")
	reset_player(Vector2(766, 176))
	await play(10, [KEY_DOWN])
	check(player().corpo.climbing, "BAIXO na beira agarra o cipo")
	await play(140, [KEY_DOWN])
	await frames(10)
	check(player().position.y == 304.0 and Game.partida.player_lives == Game.partida.max_lives,
		"desce o cipo ate o chao sem dano (y=%.0f)" % player().position.y)

	# paredao de 4 tiles: so com o feno (o pulo duplo sobe ate 60 px)
	var feno: Node2D = node("Itens/Feno1")
	reset_player(Vector2(950, 304))
	await double_jump_right(70)
	check(player().position.y > 246.0, "sem o feno, pulo duplo nao sobe o paredao (y=%.0f)" % player().position.y)
	reset_player(Vector2(836, 304))
	await play(160, [KEY_RIGHT])
	check(absf(feno.position.x - 968.0) < 1.0, "feno empurrado ate o paredao (x=%.0f)" % feno.position.x)
	reset_player(Vector2(968, 288))  # em cima do feno
	await frames(2)
	await double_jump_right(70)
	check(player().position.y == 240.0 and player().position.x > 976.0,
		"com o feno, sobe o paredao (%s)" % [player().position])

	await _test_fazenda_longa()

	# saida: conclui, salva e libera a fase 2
	check(is_instance_valid(node("Entidades/Raposa1")), "raposa no meio da fazenda")
	await concluir()
	check(Game.estado.game_state == "complete", "saida conclui o tutorial")
	check(Game.progresso.unlocked_count == 2 and Game.progresso.best.has("tutorial"), "fase 1 liberada e recorde salvo")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "tela de conclusao oferece PRÓXIMA FASE")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase1()
	Game.go_to_menu()
	await wait_room("menu")


## O resto da fazenda longa (tools/fases/fase1_longa.py): laguinho, raposa, cipo para subir,
## degraus da descida e as licoes de caixa (carregar, pousar, arremessar, empilhar).
func _test_fazenda_longa() -> void:
	_parar_inimigos()
	var vidas := Game.partida.max_lives
	print("-- fazenda: laguinho raso (nadar e mergulhar)")
	reset_player(Vector2(1400, 240))
	await frames(60)
	check(player().corpo.swim == "surface" and Game.partida.player_lives == vidas, "cai no laguinho e boia (%s)" % player().corpo.swim)
	var flores := Game.partida.current_collectibles
	reset_player(Vector2(1408, 278))
	await play(80, [KEY_DOWN])
	check(Game.partida.current_collectibles == flores + 1, "mergulhando pega a flor do fundo do laguinho")
	await frames(90)
	reset_player(Vector2(1460, 278))
	await play(50, [KEY_RIGHT], {2: KEY_SPACE})
	check(player().corpo.swim == "none" and player().position.y == 272.0 and player().position.x > 1472.0,
		"sai do laguinho pulando para a margem (%s)" % [player().position])

	print("-- fazenda: subir pelo cipo e descer pelos degraus sem dano")
	reset_player(Vector2(2030, 272))
	await play(10, [KEY_UP])
	check(player().corpo.climbing, "CIMA no pe do cipo agarra")
	await play(140, [KEY_UP])
	check(player().position.y < 200.0, "segurando CIMA sobe o cipo (y=%.0f)" % player().position.y)
	await play(40, [KEY_RIGHT])
	await frames(20)
	check(player().position.y == 160.0 and player().position.x > 2048.0, "do alto do cipo sai na beirada (%s)" % [player().position])
	reset_player(Vector2(2190, 160))
	await play(70, [KEY_RIGHT])
	await frames(40)
	check(player().position.y == 272.0 and Game.partida.player_lives == vidas,
		"da beirada ate a caixa 2 desce pelos degraus sem se machucar (%s)" % [player().position])
	reset_player(Vector2(2264, 240))  # pulando do ultimo degrau tambem nao machuca
	await play(40, [KEY_RIGHT], {2: KEY_SPACE})
	await frames(40)
	check(player().position.y == 272.0 and Game.partida.player_lives == vidas, "pulando do degrau de baixo tambem nao machuca")

	print("-- fazenda: carregar a caixa por cima do murinho")
	var c2: Caixa = node("Itens/Caixa2")
	reset_player(Vector2(2470, 272))
	await play(80, [KEY_RIGHT])
	check(c2.position.x < 2528.0 and c2.position.y == 272.0, "empurrada, a caixa para no murinho (x=%.0f)" % c2.position.x)
	c2.position = Vector2(2488, 272)
	reset_player(Vector2(2470, 272))
	player().corpo.xscale = 1
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == c2, "PEGAR levanta a caixa")
	await play(80, [KEY_RIGHT], {2: KEY_SPACE, 18: KEY_SPACE})
	check(player().position.x > 2560.0 and player().corpo.carrying == c2, "com a caixa no colo pula o murinho (x=%.0f)" % player().position.x)
	key_event(KEY_DOWN, true)
	await press_key(KEY_X)
	key_event(KEY_DOWN, false)
	await frames(30)
	check(player().corpo.carrying == null and c2.corpo.state == "idle" and c2.position.y == 272.0 and c2.position.x > 2560.0,
		"BAIXO + PEGAR pousa a caixa do outro lado (%s)" % [c2.position])

	print("-- fazenda: paredao de 4 com a caixa")
	reset_player(Vector2(2660, 272))
	await double_jump_right(70)
	check(player().position.y > 230.0, "sem a caixa o pulo duplo nao sobe o paredao (y=%.0f)" % player().position.y)
	c2.position = Vector2(2680, 272)
	reset_player(Vector2(2680, 256))
	await frames(2)
	await double_jump_right(70)
	check(player().position.y == 208.0 and player().position.x > 2688.0, "de cima da caixa sobe o paredao (%s)" % [player().position])

	print("-- fazenda: arremessar a caixa na raposa do cercado")
	_larga_caixa()
	var fox: Node2D = node("Entidades/Raposa2")
	var c3: Caixa = node("Itens/Caixa3")
	fox.position = Vector2(3070, 304)  # (parada: a caixa cai em ~3070 com o pato na beira do cercado)
	fox.start_x = 3070.0
	c3.position = Vector2(2980, 272)
	reset_player(Vector2(2964, 272))
	player().corpo.xscale = 1
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == c3, "pega a caixa 3")
	await press_key(KEY_X)
	for i in 60:
		await frames(1)
		if not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado:
			break
	check(not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado,
		"PEGAR de novo arremessa: a caixa acerta a raposa do cercado")

	print("-- fazenda: flor alta e paredao de 5 com duas caixas")
	var c4: Caixa = node("Itens/Caixa4")
	var c5: Caixa = node("Itens/Caixa5")
	flores = Game.partida.current_collectibles
	reset_player(Vector2(3380, 272))
	await double_jump_right(50)
	check(Game.partida.current_collectibles == flores, "do chao a flor da laje alta nao se pega")
	c4.position = Vector2(3376, 272)
	reset_player(Vector2(3376, 256))
	await frames(2)
	# pulo duplo reto e, no alto, para a direita (de lado o pato bate na quina da laje)
	for i in 70:
		if i == 1 or i == 15:
			key_event(KEY_SPACE, true)
		if i == 24:
			key_event(KEY_RIGHT, true)
		await frames(1)
		if i == 1 or i == 15:
			key_event(KEY_SPACE, false)
		if Game.partida.current_collectibles > flores:
			break
	key_event(KEY_RIGHT, false)
	await get_tree().process_frame
	await frames(40)  # (pega a flor ainda no ar: espera pousar na laje)
	check(Game.partida.current_collectibles == flores + 1 and player().position.y == 208.0,
		"de cima da caixa alcanca a laje e a flor alta (%s)" % [player().position])
	c4.position = Vector2(3606, 272)
	c5.position = Vector2(3500, 272)
	reset_player(Vector2(3606, 256))
	await frames(2)
	await double_jump_right(70)
	check(player().position.y > 200.0, "com uma caixa so nao sobe o paredao de 5 (y=%.0f)" % player().position.y)
	c5.position = Vector2(3606, 256)
	await frames(20)
	check(c5.position.y == 256.0 and c5.corpo.state == "idle", "uma caixa fica empilhada em cima da outra (y=%.0f)" % c5.position.y)
	reset_player(Vector2(3606, 240))
	await frames(2)
	await double_jump_right(70)
	check(player().position.y == 192.0 and player().position.x > 3616.0, "de cima das duas caixas sobe o paredao de 5 (%s)" % [player().position])


## Solta a caixa que o pato estiver carregando (para um trecho nao herdar a do anterior).
func _larga_caixa() -> void:
	var p := player()
	if p.corpo.carrying != null:
		p.corpo.carrying.drop()
		p.corpo.carrying = null


func _test_fase1() -> void:
	print("-- fase 2 (caminho: da fazenda ao brejo)")
	check(Game.estado.current_level_name == "fase1" and Game.partida.total_collectibles == 4, "fase 1 carregada com 4 flores")
	var par: Node = node("Parallax")
	check(par.mostrar_torre, "torre aparece ao fundo")
	check(par.hora == 1 and par.torre_distancia == 1, "fase 1: dia claro, torre longe")

	# buraco sem fundo: perde vida e volta ao inicio
	reset_player(Vector2(256, 304))
	await play(60, [KEY_RIGHT])
	await frames(60)
	check(Game.partida.player_lives == Game.partida.max_lives - 1 and player().position.x < 100.0,
		"cair no buraco custa 1 vida e volta ao inicio")

	# caixa 1: o ressalto vai ate o paredao; empurrada, ela para encostada nele; paredao so com ela
	var c1: Caixa = node("Itens/Caixa1")
	reset_player(Vector2(500, 288))
	await play(150, [KEY_RIGHT])
	await frames(30)
	check(c1.position.y == 288.0 and absf(c1.position.x - 632.0) <= 1.0,
		"caixa empurrada pelo ressalto para encostada no paredao (%s)" % [c1.position])
	reset_player(Vector2(500, 288))
	await double_jump_right(80)
	check(player().position.y > 230.0, "do ressalto nao alcanca o planalto (y=%.0f)" % player().position.y)
	c1.position = Vector2(632, 288)
	reset_player(Vector2(632, 272))
	await frames(2)
	await double_jump_right(70)
	check(player().position.y == 224.0, "com a caixa no pe do paredao, sobe (y=%.0f)" % player().position.y)

	# a porta e a placa de pressao sairam (so na torre): um muro de 4 que so se sobe com a caixa
	var cena := get_tree().current_scene
	check(cena.get_node_or_null("Mecanicas/Porta1") == null and cena.get_node_or_null("Mecanicas/Placa1") == null,
		"fase 2 sem porta nem placa de pressao")
	reset_player(Vector2(890, 224))
	await double_jump_right(70)
	check(player().position.x < 912.0, "sem a caixa o muro nao se pula (x=%.0f)" % player().position.x)
	var c2: Caixa = node("Itens/Caixa2")
	c2.position = Vector2(896, 224)
	reset_player(Vector2(896, 208))
	await frames(2)
	await hop_to(928.0, 160.0)
	check(player().position.y == 160.0, "de cima da caixa sobe o muro (y=%.0f)" % player().position.y)
	await play(70, [KEY_RIGHT])
	await frames(40)
	check(player().position.x > 950.0 and Game.partida.player_lives == Game.partida.max_lives,
		"e desce do outro lado pelo degrau sem dano (%s)" % [player().position])

	print("-- fase 2: guardas de caixa (caixa perdida volta ao inicio)")
	check(cena.get_node_or_null("Mecanicas/GuardaCaixa1") != null and cena.get_node_or_null("Mecanicas/GuardaCaixa2") != null,
		"guardas das duas caixas")
	c2.position = Vector2(928, 160)  # parada no topo do muro
	reset_player(Vector2(760, 224))
	await frames(70)
	check(c2.position == Vector2(872, 224), "caixa parada no topo do muro volta ao inicio (%s)" % [c2.position])
	c2.position = Vector2(1040, 272)
	reset_player(Vector2(928, 160))  # pato do outro lado: a guarda nao mexe
	await frames(70)
	check(c2.position == Vector2(1040, 272), "com o pato fora do lado da guarda a caixa fica (%s)" % [c2.position])
	c2.position = Vector2(872, 224)
	var c1b: Caixa = node("Itens/Caixa1")
	c1b.position = Vector2(680, 224)  # no planalto, fora do alcance do pato embaixo
	reset_player(Vector2(560, 288))
	await frames(70)
	check(c1b.position == Vector2(520, 288), "caixa 1 presa no planalto volta ao inicio (%s)" % [c1b.position])

	# raposa 2 guarda o patamar: arremessar a caixa 3
	var fox2: Node2D = node("Entidades/Raposa2")
	var c3: Caixa = node("Itens/Caixa3")
	c3.position = Vector2(1060, 272)
	reset_player(Vector2(1044, 272))
	player().corpo.xscale = 1
	fox2.position = Vector2(1150, 256)
	fox2.start_x = 1150.0
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == c3, "pega a caixa 3")
	reset_player(Vector2(1092, 272))
	player().corpo.carrying = c3
	player().corpo.xscale = 1
	fox2.position = Vector2(1150, 256)
	check(fox2.derrota_inicio() >= 0, "raposa do patamar tem a animacao de derrota")
	await press_key(KEY_X)
	for i in 60:
		await frames(1)
		if not is_instance_valid(fox2) or fox2.is_queued_for_deletion() or fox2.derrotado:
			break
	check(not is_instance_valid(fox2) or fox2.is_queued_for_deletion() or fox2.derrotado, "caixa arremessada derrota a raposa do patamar")
	c3.position = Vector2(1000, 272)  # tira a caixa do caminho
	reset_player(Vector2(1100, 272))
	await double_jump_right(70)
	check(player().position.y > 216.0, "do chao baixo nao alcanca o alto (y=%.0f)" % player().position.y)
	reset_player(Vector2(1176, 256))
	await double_jump_right(70)
	check(player().position.y == 208.0, "do patamar alcanca o alto (y=%.0f)" % player().position.y)

	# plataforma movel atravessa o buraco largo
	var plat: Node2D = node("Mecanicas/PlataformaMovel")
	for i in 600:
		await frames(1)
		if plat._t == 0.0 and plat._wait > 0:
			break
	reset_player(Vector2(plat.position.x + 24.0, 192))
	for i in 600:
		await frames(1)
		if plat._t == 1.0:
			break
	await play(40, [KEY_RIGHT])
	await frames(20)
	check(player().position.x > 1616.0 and player().position.y == 192.0,
		"plataforma leva ate o outro lado (%s)" % [player().position])

	print("-- fase 2: transicao gradual da fazenda para o brejo")
	var amb: Ambiente = node("Ambiente")
	check(amb.tipo != TipoAmbiente.Tipo.BREJO, "a fase 2 nao vira brejo inteira (tipo %d)" % amb.tipo)
	check(node("TerrenoUmido") != null and node("TerrenoSeguinte") != null
		and (node("TerrenoSeguinte") as TileMapLayer).tile_set.resource_path.ends_with("brejo_solida.tres"),
		"o chao vai ficando umido e termina na lama do brejo")
	check(node("Parallax").tema_seguinte >= 0 and node("Parallax").transicao >= 1000.0,
		"a paisagem muda aos poucos ao longo da fase (transicao %.0f)" % node("Parallax").transicao)
	await frames(3)
	var lama: Vector2i = (node("TerrenoSeguinte") as TileMapLayer).get_used_cells()[0]
	var sobre_lama := Vector2(lama.x * 16 + 8, lama.y * 16 - 24)
	check(amb.bichos.tipo_em(sobre_lama) == TipoAmbiente.Tipo.BREJO and amb.bichos.tipo_em(Vector2(200, 250)) != TipoAmbiente.Tipo.BREJO,
		"bichos pelo chao: vaga-lume sobre a lama do brejo, borboleta no comeco da fase")

	# saida
	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase1"), "saida conclui a fase 2 e salva")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase2()


func _test_fase2() -> void:
	print("-- fase 3 (o brejo)")
	check(Game.estado.current_level_name == "fase2" and Game.partida.total_collectibles == 4, "fase 3 carregada com 4 flores")
	check(Game.fases.lista[Game.fases.indice("fase2")]["name"] == "O BREJO", "a fase 3 se chama O BREJO")
	check((node("Ambiente") as Ambiente).tipo == TipoAmbiente.Tipo.BREJO and node("Parallax").tema == 12,
		"brejo inteiro: vaga-lumes, nevoa e a paisagem do brejo")
	check(get_tree().get_nodes_in_group("agua").all(func(a: AguaFase) -> bool: return a.estilo == "brejo"), "agua turva do brejo")
	var terreno_b: TileMapLayer = node("Terreno")
	check(terreno_b.tile_set.resource_path.ends_with("brejo_solida.tres"), "chao de lama do brejo")
	var raizes: Node2D = node("Mecanicas/RaizesMangue1")
	var sem_coluna := true
	for y in 22:
		sem_coluna = sem_coluna and terreno_b.get_cell_source_id(Vector2i(68, y)) == -1 and terreno_b.get_cell_source_id(Vector2i(69, y)) == -1
	check(raizes != null and sem_coluna, "a coluna de pedra virou raizes de mangue")
	check(get_tree().get_nodes_in_group("tronco_boiando").size() == 2, "dois troncos boiando no brejo")
	var j1: Node2D = node("Entidades/Jacare1")
	var j2: Node2D = node("Entidades/Jacare2")
	# jacares fora do caminho enquanto testa o nado
	for j in [j1, j2]:
		j.set_physics_process(false)
		j.position = Vector2(-500, 0)

	# boiar: cair de 100 px na agua nao machuca e o pato fica na linha d'agua
	reset_player(Vector2(300, 200))
	await frames(90)
	check(player().corpo.swim == "surface" and absf(player().position.y - 310.0) < 0.6,
		"cai na agua e boia (y=%.1f, %s)" % [player().position.y, player().corpo.swim])
	check(Game.partida.player_lives == Game.partida.max_lives, "cair na agua nao machuca")

	# mergulhar, gastar folego, voltar e respirar
	await play(40, [KEY_DOWN])
	check(player().corpo.swim == "dive" and player().position.y > 330.0, "BAIXO mergulha (y=%.0f)" % player().position.y)
	check(player().corpo.air < CorpoPato.AIR_MAX and Game.partida.show_air, "folego gasta mergulhado e aparece no HUD")
	await frames(120)
	check(player().corpo.swim == "surface", "sem apertar nada volta a superficie")
	await frames(100)
	check(player().corpo.air == CorpoPato.AIR_MAX, "na superficie o folego volta")

	# flor no fundo do lago
	reset_player(Vector2(328, 310))
	var before := Game.partida.current_collectibles
	await play(80, [KEY_DOWN])
	check(Game.partida.current_collectibles == before + 1, "mergulhando pega a flor do fundo")
	await frames(120)

	# sem folego: perde 1 coracao e volta a superficie
	reset_player(Vector2(250, 310))
	await play(10, [KEY_DOWN])
	player().corpo.air = 8
	await play(20, [KEY_DOWN])
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "sem folego perde 1 coracao")
	check(player().corpo.swim == "surface" and player().corpo.air == CorpoPato.AIR_MAX, "e volta a superficie com folego")
	await frames(130)

	# sair da agua pulando para a margem
	reset_player(Vector2(220, 310))
	await play(40, [KEY_LEFT], {2: KEY_SPACE})
	check(player().corpo.swim == "none" and player().position.y == 304.0 and player().position.x < 208.0,
		"ESPACO sai da agua para a margem (%s)" % [player().position])

	# caixa boia e vira degrau para o patamar
	var cx: Caixa = node("Itens/Caixa1")
	reset_player(Vector2(484, 304))
	await play(70, [KEY_RIGHT])
	await frames(60)
	check(absf(cx.position.y - 308.0) < 0.6 and cx.is_in_group("solid"), "caixa empurrada para o lago boia (y=%.1f)" % cx.position.y)
	reset_player(Vector2(cx.position.x - 15.0, 310))
	await play(260, [KEY_RIGHT])
	check(cx.position.x > 780.0, "nadando empurra a caixa pelo lago (x=%.0f)" % cx.position.x)
	reset_player(Vector2(796, 310))
	cx.position = Vector2(-300, 308)  # tira a caixa para testar sem ela
	await frames(2)
	await double_jump_right(70)
	check(player().position.y > 245.0, "da agua, sem caixa, nao alcanca o patamar (y=%.0f)" % player().position.y)
	cx.position = Vector2(808, 308)
	await frames(10)
	reset_player(Vector2(808, 292))
	await frames(2)
	await double_jump_right(70)
	check(player().position.y == 240.0, "de cima da caixa boiando alcanca o patamar (y=%.0f)" % player().position.y)

	# raizes de mangue (no lugar da coluna de pedra): so mergulhando
	reset_player(Vector2(1060, 310))
	await play(60, [KEY_RIGHT])
	check(player().position.x < 1082.0, "as raizes bloqueiam na superficie (x=%.0f)" % player().position.x)
	await play(150, [KEY_DOWN, KEY_RIGHT])
	await frames(60)
	check(player().position.x > 1120.0, "mergulhando passa por baixo das raizes (x=%.0f)" % player().position.x)

	# jacare: pisao na superficie derrota; mergulhado nao pode ser pisado; encostar morde
	j1.state = "surface"
	j1.position = Vector2(664, j1._target_y())
	j1.set_physics_process(true)
	await frames(3)
	check(j1.stompable, "jacare na superficie pode ser pisado")
	check(j1.derrota_inicio() >= 0, "jacare tem os 16 quadros de derrota na tira")
	reset_player(Vector2(j1.position.x, 270))
	player().corpo.spdv = 3.0
	await frames(10)
	check(not is_instance_valid(j1) or j1.is_queued_for_deletion() or j1.derrotado, "pisao derrota o jacare")
	check(Game.partida.player_lives == Game.partida.max_lives, "pisao no jacare nao machuca")
	j2.position = Vector2(1208, 310)
	j2.state = "dive"
	j2._timer = 300
	j2.velocidade = 0.0
	j2.set_physics_process(true)
	await frames(60)
	check(not j2.stompable, "jacare mergulhado nao pode ser pisado")
	j2.state = "surface"
	await frames(60)
	reset_player(Vector2(1194, 310))
	await frames(10)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "encostar no jacare machuca")

	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase2"), "saida conclui a fase 2 e salva")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase3()


func _test_fase3() -> void:
	print("-- fase 3 (mini-chefe jacare)")
	check(Game.estado.current_level_name == "fase3" and Game.partida.total_collectibles == 4, "fase 3 carregada com 4 flores")
	check(node("Parallax").hora == 5 and node("Parallax").torre_distancia == 3 and node("Parallax").tema == 13,
		"fase 4: brejo fundo, torre perto")
	check((node("Ambiente") as Ambiente).tipo == TipoAmbiente.Tipo.BREJO, "a arena do jacare e brejo (vaga-lumes, nevoa)")
	check(get_tree().get_nodes_in_group("tronco_boiando").size() == 3, "tres troncos boiando na arena (no lugar das plataformas)")
	check(not node("Parallax").mostrar_celeiro and node("Parallax").celeiro_lugar().is_empty(),
		"pantano do jacare sem celeiro de fundo (ele boiaria atras da agua)")
	check(node("Luz").ambiente() != Color.WHITE and node("Luz").get_child(0).visible,
		"entardecer: a cena ganha o tom da hora")
	var boss: Node2D = node("Entidades/JacareGigante")
	var arena: ArenaChefe = node("Mecanicas/ArenaChefe")
	for j in [node("Entidades/Jacare1"), node("Entidades/Jacare2")]:
		j.set_physics_process(false)
		j.position = Vector2(-500, 0)
	await frames(5)
	check(arena != null and arena.portoes_invisiveis and arena.portoes.entrada.size() == 1 and arena.portoes.saida.size() == 1,
		"arena do jacare com barreira invisivel na entrada e na saida")
	check(arena.retangulo.size.x >= 384.0 and arena.retangulo.size.y >= 216.0
		and arena.retangulo.end.y == 416.0, "arena do tamanho da tela, encostada no fundo da sala")
	# como a do gaviao: a arena inteira cabe numa tela so (camera parada) e e simetrica
	var meio: float = arena.retangulo.get_center().x
	check(arena.retangulo.size.x == 384.0, "arena do jacare cabe inteira na tela (camera parada)")
	check(is_equal_approx(arena.portoes_entrada[0].x + 8.0 - meio, meio - (arena.portoes_saida[0].x + 8.0))
		and is_equal_approx(boss.corpo.water.get_rect().get_center().x, meio),
		"portoes e lago espelhados em volta do meio da arena")
	check(not arena.retangulo.grow(64.0).has_point(node("Itens/Checkpoint1").position),
		"checkpoint antes da arena, com folga da margem de deteccao (o pato reaparece fora dela)")
	check(boss.corpo.state == "espera" and arena.ciclo.estado == "aberta" and not Game.sala.camera_limit.has_area(),
		"chefe espera e a arena esta aberta")
	# o lago vai de portao a portao (sem canto seco): o corpo do chefe nunca entra num portao
	# (senao o portao espera para sempre), mas colado no portao o pato continua ao alcance
	var nado: Rect2 = boss.corpo.water.get_rect()
	check(nado == Rect2(816, 304, 352, 80), "lago de portao a portao (%s)" % [nado])
	for cel in [Vector2i(51, 19), Vector2i(52, 19), Vector2i(71, 19), Vector2i(72, 19)]:
		check((node("Terreno") as TileMapLayer).get_cell_source_id(cel) == -1, "sem canto seco no lago (celula %s vazia)" % [cel])
	var mais_esq: float = boss.corpo.clamp_x(nado.position.x) - boss.corpo.HALF_W
	var mais_dir: float = boss.corpo.clamp_x(nado.end.x) + boss.corpo.HALF_W
	for g in arena.portoes.entrada + arena.portoes.saida:
		check(mais_dir <= g.get_rect().position.x or mais_esq >= g.get_rect().end.x,
			"o corpo do chefe nunca entra no portao em x=%.0f" % g.position.x)
	# sem barranco de terra sobre os portoes: a arena fica aberta no visual
	var terreno: TileMapLayer = node("Terreno")
	var sem_barranco := true
	for col in [50, 51, 72, 73]:
		for lin in 16:
			sem_barranco = sem_barranco and terreno.get_cell_source_id(Vector2i(col, lin)) == -1
	check(sem_barranco, "sem barrancos de terra sobre a entrada e a saida")
	check(node("Decoracao/JuncoBarrancoEntrada") != null and node("Decoracao/JuncoBarrancoSaida") != null,
		"juncos ao pe dos barrancos da entrada e da saida")

	# entrar pela entrada fecha a arena atras do pato; a camera so mostra a lagoa
	reset_player(Vector2(838, 304))
	await frames(3)
	check(arena.ciclo.fechada() and Game.sala.camera_limit == arena.retangulo, "pato passou da entrada: arena fecha")
	await frames(45)
	var ent: PortaoArena = arena.portoes.entrada[0]
	check(ent.fechado() and ent.is_in_group("solid") and not arena.portoes.saida[0].aberto(),
		"portao da entrada fechado e solido; saida fechada")
	check(ent.invisivel and ent.get_rect().position.y <= arena.retangulo.position.y - 32.0,
		"a barreira e invisivel e alta (ninguem pula por cima): %s" % [ent.get_rect()])
	var x_ent := player().position.x
	await hold(KEY_LEFT, 40)
	check(player().position.x >= ent.get_rect().end.x + 6.0, "a barreira invisivel segura o pato (x=%.0f)" % player().position.x)
	check(Game.sala.cam_pos.x >= arena.retangulo.position.x and Game.sala.cam_pos.x + 384.0 <= arena.retangulo.end.x,
		"camera nao mostra nada fora da arena (x=%.0f)" % Game.sala.cam_pos.x)
	check(boss.corpo.state != "espera" and Game.partida.boss_hp == 5, "portoes fechados: chefe acorda (%s)" % boss.corpo.state)
	check(boss.corpo.dano() == 0, "chefe inteiro, sem marcas de dano")

	# ciclo completo sozinho (pato invencivel nadando longe da ponta do tronco: o bote crava)
	Game.partida.debug_invincible = true
	reset_player(Vector2(842, 310))
	var seen := {}
	for i in 1500:
		await frames(1)
		seen[boss.corpo.state] = true
		if seen.has("preso"):
			break
	Game.partida.debug_invincible = false
	check(seen.has("aviso") and seen.has("salto") and seen.has("mordida_aviso") and seen.has("mordida")
		and seen.has("preso") and not seen.has("dor"),
		"ciclo: bolhas, salto, aviso do bote e mordida presa no tronco, sem dor de dente (%s)" % [seen.keys()])
	var arte_j: Texture2D = load("res://scripts/nucleo/sprites.gd").art("chefe_jacare")
	check(arte_j != null and arte_j.get_width() == 88 * boss.desenho.QUADROS and arte_j.get_height() == 36 * 5
		and boss.desenho.QUADROS == 112, "arte nova do jacare: quadros de 88x36 (boca longa), 7 estados de 16 e 5 linhas de dano")

	print("-- troncos boiando")
	var tronco: TroncoBoiando = node("Mecanicas/TroncoArena1")
	reset_player(Vector2(904, 280))
	await frames(30)
	check(absf(player().position.y - (tronco.position.y - 6.0)) <= 2.0 and player().corpo.swim == "none",
		"o pato para em cima do tronco boiando (y=%.0f)" % player().position.y)
	check(tronco.afundado_px >= 1, "o tronco afunda um pouco com o pato em cima")
	# salto acerta quem esta no tronco (parado em cima dele: pousando, contaria como pisao)
	reset_player(Vector2(904, 298))
	await frames(20)
	boss.position = Vector2(904, boss.position.y)
	boss.corpo.target_x = 904.0
	boss.corpo.leaps_left = 1
	boss.ciclo.force_state("aviso", 1)
	await frames(80)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "salto do chefe acerta o pato no tronco")

	print("-- pisao vale mesmo com o jacare atacando")
	reset_player(Vector2(1040, 230))  # (no vao entre os troncos 2 e 3)
	boss.ciclo.force_state("mordida_aviso", 999)  # (vai para a ponta do tronco mais perto do pato)
	await frames(1)
	player().corpo.spdv = 3.0
	await frames(25)
	check(boss.hp == 4 and boss.corpo.state == "ferido" and Game.partida.player_lives == Game.partida.max_lives,
		"pisar no jacare na hora da mordida tambem acerta (hp %d, %s)" % [boss.hp, boss.corpo.state])
	boss.hp = 5
	Game.partida.boss_hp = 5
	boss._hurt_until = -1
	boss.ciclo.force_state("aviso", 999)
	boss.position.y = boss.corpo.surface() + boss.corpo.DEEP
	await frames(2)
	check(not boss.stompable and not boss.vida.pode_levar_golpe(), "submerso (bolhas) nao da para pisar")
	boss.hit(1)
	check(boss.hp == 5, "submerso o golpe nao conta")

	# mordida pega quem nada perto
	reset_player(Vector2(1110, 310))
	boss.position = Vector2(1080, boss.position.y)
	boss.corpo.dir = 1
	boss.ciclo.force_state("mordida_aviso", 5)
	await frames(30)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "mordida pega quem esta perto")

	# sem canto seguro: colado no portao da entrada o salto (so vertical) ainda pega o pato
	reset_player(Vector2(823, 310))
	boss.position = Vector2(boss.corpo.clamp_x(0.0), boss.position.y)
	boss.corpo.target_x = boss.position.x
	boss.corpo.leaps_left = 1
	boss.ciclo.force_state("aviso", 1)
	var x_salto: float = boss.position.x
	var so_vertical := true
	var saltou := false
	for i in 80:
		await frames(1)
		if boss.corpo.state == "salto":
			saltou = true
			so_vertical = so_vertical and boss.position.x == x_salto
		elif saltou:
			break  # caiu na agua: dali ele nada para a mordida
	check(saltou and so_vertical and x_salto == 850.0, "o salto no canto e so vertical (x=%.0f)" % boss.position.x)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "colado no portao da entrada o salto acerta o pato")
	# e colado no portao da saida a mordida normal (bote de 10 px) alcanca
	reset_player(Vector2(1160, 310))
	boss.position = Vector2(1114, boss.position.y)
	boss.corpo.dir = 1
	boss.ciclo.force_state("mordida_aviso", 1)
	await frames(30)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "colado no portao da saida a mordida acerta o pato")

	print("-- mordida presa no tronco")
	# esquiva certa: do tronco mordido para o vizinho (o corpo passa por baixo dele sem machucar)
	boss._hurt_until = -1
	boss.mordida.solta_tronco()  # (algum tronco ainda mordido pelo teste anterior volta a boiar)
	boss.corpo.state = "espera"
	reset_player(Vector2(905, 298))  # parado no tronco 1
	await frames(30)
	boss.corpo.state = "mordida_aviso"
	boss.corpo.timer = 999
	boss.corpo.dir = 1
	boss.position = Vector2(933, boss.corpo.surface())  # bote na ponta esquerda do tronco 2
	var esquiva_ok := true
	var visto := ""
	for i in 60:
		await frames(1)
		if boss.get_mask().intersects(player().get_mask()) and esquiva_ok:
			esquiva_ok = false
			visto = "%s %s x %s %s" % [boss.corpo.state, boss.get_mask(), player().get_mask(), player().position]
	check(esquiva_ok and Game.partida.player_lives == Game.partida.max_lives,
		"esquiva para o tronco vizinho: o bote na ponta do outro tronco nao machuca (%s)" % visto)
	# o bote acerta quem ficou no tronco
	boss.corpo.state = "espera"  # (parado enquanto o pato assenta no tronco)
	reset_player(Vector2(992, 298))
	await frames(20)
	boss.ciclo.force_state("mordida_aviso", 1)
	var morde_preso := false
	for i in 40:
		await frames(1)
		morde_preso = morde_preso or boss.corpo.state == "preso"
	check(Game.partida.player_lives == Game.partida.max_lives - 1 and not morde_preso,
		"o bote acerta o pato parado no tronco (e ele solta, sem ficar preso)")
	await frames(90)
	# pulou fora: a boca crava na ponta do tronco
	reset_player(Vector2(842, 330))
	player().corpo.swim = "dive"
	boss.ciclo.force_state("preso", 999)
	var ponta_ok: bool = boss.mordida.tronco != null and absf(boss.position.x - boss.mordida.bite_x) < 0.5 		and absf(boss.mordida.bite_x - ((boss.mordida.tronco.get_rect().position.x if boss.corpo.dir == 1 else boss.mordida.tronco.get_rect().end.x)
			- boss.mordida.PRESO_ALCANCE * boss.corpo.dir)) < 0.5
	check(ponta_ok and boss.mordida.tronco.esta_mordido(), "preso crava a boca na ponta do tronco (x=%.0f)" % boss.position.x)
	check(not boss.harmful() and boss.stompable, "preso (estrelinhas): nao machuca e pode ser pisado")
	reset_player(Vector2(boss.position.x - 20.0 * boss.corpo.dir, 310))
	await frames(20)
	check(Game.partida.player_lives == Game.partida.max_lives, "encostar no jacare preso nao machuca")
	# soltou: quem esta parado na ponta do tronco mordido nao leva dano enquanto ele mergulha
	var t_mordido: TroncoBoiando = boss.mordida.tronco
	var ponta_x: float = t_mordido.get_rect().position.x + 6.0 if boss.corpo.dir == 1 else t_mordido.get_rect().end.x - 6.0
	boss.corpo.timer = 2
	await frames(1)
	reset_player(Vector2(ponta_x, 298))
	var soltou_seguro := true
	var nadou := false
	for i in 40:
		await frames(1)
		if boss.corpo.state == "nadando":
			nadou = true
			if boss.corpo.carencia > 0:
				soltou_seguro = soltou_seguro and not boss.harmful()
	check(nadou and soltou_seguro and Game.partida.player_lives == Game.partida.max_lives,
		"soltar o tronco nao machuca quem esta na ponta dele")
	boss.hp = 5  # (parado em cima da cabeca o pato pode ter pisado: volta inteiro)
	Game.partida.boss_hp = 5
	boss._hurt_until = -1

	# 1 pisao deixa marca; reaparecer no checkpoint reabre tudo e o chefe volta inteiro
	boss.ciclo.force_state("preso", 999)
	await frames(2)
	reset_player(Vector2(boss.position.x, 260))
	player().corpo.spdv = 3.0
	await frames(12)
	check(is_instance_valid(boss) and boss.hp == 4 and boss.corpo.dano() == 1,
		"golpe deixa marca de dano (estagio %d)" % (boss.corpo.dano() if is_instance_valid(boss) else -1))
	reset_player(node("Itens/Checkpoint1").position)
	await frames(3)
	check(arena.ciclo.estado == "aberta" and ent.aberto() and not Game.sala.camera_limit.has_area(),
		"pato no checkpoint: arena reabre e a camera solta")
	check(boss.corpo.state == "espera" and boss.hp == 5 and boss.corpo.dano() == 0, "chefe volta ao inicio, inteiro")
	reset_player(Vector2(838, 304))
	await frames(50)
	check(arena.ciclo.estado == "luta" and boss.corpo.state != "espera", "entrar de novo recomeca a luta")

	# 5 pisoes no jacare preso no tronco derrotam e abrem a saida
	for k in 5:
		if not is_instance_valid(boss) or boss.is_queued_for_deletion():
			break
		boss.ciclo.force_state("preso", 999)
		await frames(2)
		reset_player(Vector2(boss.position.x, 260))
		player().corpo.spdv = 3.0
		await frames(12)
		if k == 0:
			check(is_instance_valid(boss) and boss.hp == 4 and boss.corpo.state == "ferido" and Game.partida.boss_hp == 4,
				"pisao no jacare preso tira 1 de vida")
			check(Game.partida.player_lives == Game.partida.max_lives, "pisao certo nao machuca")
		if k > 0 and k < 4:
			var estagio: int = boss.corpo.dano() if is_instance_valid(boss) else -1
			check(estagio == k + 1, "as marcas de dano se somam (estagio %d)" % estagio)
		if k == 4:
			check(arena.ciclo.estado == "vencida" and not arena.portoes.saida[0].aberto() and Game.sala.camera_limit.has_area(),
				"logo depois da vitoria a camera ainda esta presa")
			break
		await frames(60)
	check(is_instance_valid(boss) and boss.derrotado and boss.corpo.state in ["desmaio", "desmaiado"]
		and not boss.is_in_group("enemy") and not boss.harmful(),
		"5 pisoes derrotam o jacare gigante: ele desmaia no lugar (nao some)")
	for i in 200:
		await frames(1)
		if arena.ciclo.estado == "liberada":
			break
	check(arena.ciclo.estado == "liberada" and arena.portoes.saida[0].aberto() and not arena.portoes.saida[0].is_in_group("solid")
		and not Game.sala.camera_limit.has_area() and not Game.partida.boss_visible,
		"saida abre e a camera solta para mostrar a continuacao")
	check(is_instance_valid(boss) and boss.corpo.state == "desmaiado" and boss.position.y == boss.corpo.y_boia,
		"o jacare desmaiado continua boiando no lugar depois de a saida abrir")
	print("-- jacare desmaiado: plataforma de mao unica")
	reset_player(Vector2(boss.position.x, 250))
	for i in 60:
		await frames(1)
		if player().position.y == boss.get_rect().position.y:
			break
	await frames(5)
	check(player().position.y == boss.get_rect().position.y and Game.partida.player_lives == Game.partida.max_lives,
		"o pato solto em cima pousa no dorso do jacare desmaiado sem se machucar (y=%.0f)" % player().position.y)
	reset_player(Vector2(boss.position.x - 30.0, 330))
	player().corpo.swim = "dive"
	await frames(3)
	check(not boss.is_in_group("solid"), "nadando por baixo o dorso nao e solido")
	await play(40, [KEY_DOWN, KEY_RIGHT])
	check(player().position.x > boss.position.x + 10.0 and Game.partida.player_lives == Game.partida.max_lives,
		"o pato nada por baixo do jacare desmaiado (x=%.0f)" % player().position.x)

	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase3"), "saida conclui a fase 3 e salva")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 3 leva a fase 4")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase4()


## Gaviaozinho novo: patrulha baixa (altura_voo acima do chao reto) e lenta, demora a avistar o
## pato e, avistou, a investida inteira (preparo, investida, recuperacao: cada parte com pelo
## menos 16 quadros de fisica) sem nunca entrar em solido; depois volta para a patrulha.
func _test_gaviaozinho(gv: Node2D, chao: float) -> void:
	print("-- gaviaozinho: voa baixo e devagar, demora a avistar, investida inteira")
	for e in get_tree().get_nodes_in_group("enemy"):
		if e != gv:
			e.set_physics_process(false)
			e.position = Vector2(-500, -500)
	check(gv.corpo.cruise_y == chao - gv.altura_voo and gv.altura_voo == 20.0 and gv.velocidade < 0.5
		and gv.tempo_avistar >= 30, "patrulha baixa (y=%.0f, 20 px acima do chao) e lenta (%.2f px/quadro)" % [gv.corpo.cruise_y, gv.velocidade])
	check(load("res://scripts/nucleo/sprites.gd").has_art(DesenhoGaviaozinho.ARTE_ATAQUE), "arte nova do ataque (gaviaozinho_ataque.png)")
	Game.partida.debug_invincible = true
	gv.position = Vector2(gv.corpo.start_x, gv.corpo.cruise_y)
	gv.corpo.dir = 1
	gv.corpo.cooldown = 0
	gv.corpo.avistar = 0.0
	gv.corpo.state = "voo"
	reset_player(Vector2(gv.corpo.start_x + 40.0, chao))
	var ate_avistar := -1
	for i in 120:
		await frames(1)
		if gv.corpo.state != "voo":
			ate_avistar = i + 1
			break
	check(ate_avistar >= gv.tempo_avistar and ate_avistar <= gv.tempo_avistar + 10,
		"so avista o pato depois de olhar um tempo (%d quadros)" % ate_avistar)
	var dur := {}
	var em_solido := 0
	for i in 600:
		await frames(1)
		dur[gv.corpo.state] = int(dur.get(gv.corpo.state, 0)) + 1
		if Solids.hits(Solids.snapshot(get_tree()), gv.get_mask()):
			em_solido += 1
		if gv.corpo.state == "voo":
			break
	Game.partida.debug_invincible = false
	check(int(dur.get("preparo", 0)) + 1 >= 16 and int(dur.get("investida", 0)) >= 16 and int(dur.get("recuperacao", 0)) >= 16,
		"avistou: investida na hora com a animacao inteira (%s)" % [dur])
	check(gv.corpo.state == "voo" and em_solido == 0, "e volta para a patrulha sem entrar em parede (%d quadros dentro)" % em_solido)


## Comeco de uma fase com entrada andando: o pato vem da borda (estado "chegando", sem obedecer
## e com o relogio parado) ate o ponto inicial, e ai volta a obedecer.
func _confere_chegada(alvo: Vector2) -> void:
	var p := player()
	var t0 := Game.partida.level_elapsed_seconds
	check(p.corpo.player_state == "chegando" and p.position.x < alvo.x and p.caminhada.ponto_inicial() == alvo,
		"%s: o pato entra andando pela borda ate %s (%s, x=%.0f)" % [Game.estado.current_level_name, alvo, p.corpo.player_state, p.position.x])
	for i in 300:
		await frames(1)
		if p.corpo.player_state != "chegando":
			break
	check(p.corpo.player_state == "alive" and p.position == alvo and Game.partida.level_elapsed_seconds - t0 < 0.1,
		"chega ao ponto inicial e volta a obedecer, sem contar tempo (%s)" % [p.position])


## Para os inimigos da lista (para testar uma coisa de cada vez).
func park(paths_: Array) -> void:
	for path: String in paths_:
		var n: Node2D = node(path)
		n.set_physics_process(false)
		n.position = Vector2(-500, -500)


func _parar_inimigos() -> void:
	for e in get_tree().get_nodes_in_group("enemy"):
		if e.is_in_group("chefe"):
			continue
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)


func _test_fase4() -> void:
	print("-- fase 5: o corredor do rei (escadas, chave, placa, saida pela placa)")
	check(Game.estado.current_level_name == "fase4" and Game.partida.total_collectibles == 3, "corredor do rei carregado com 3 flores")
	check(get_tree().current_scene.get_node_or_null("PortalChegada") == null and get_tree().current_scene.entrada_andando,
		"sem portal de chegada: o pato entra andando pela borda")
	await _confere_chegada(Vector2(72, 240))
	await _test_gaviaozinho(node("Entidades/Gaviaozinho1"), 192.0)
	_parar_inimigos()
	var p := player()
	print("-- fase 5: o comeco e a passagem do brejo para a entrada da torre")
	var brejo4: TileMapLayer = node("TerrenoBrejo")
	var col_max := -1
	var col_min := 999
	for c in brejo4.get_used_cells():
		col_max = maxi(col_max, c.x)
		col_min = mini(col_min, c.x)
	check(brejo4.tile_set.resource_path.ends_with("brejo_solida.tres") and col_min == 0
		and col_max * 16 < 400, "o corredor comeca na lama do brejo, so ate a entrada da torre (ate x=%d)" % (col_max * 16 + 16))
	check(node("Parallax").tema_anterior >= 0 and node("Parallax").anterior_ate > 200.0,
		"a paisagem do comeco ainda e a do brejo (a parede da torre entra pela direita)")
	print("-- escadas (blocos diagonais)")
	reset_player(Vector2(552, 240))
	Input.action_press("right")
	var no_ar := 0
	for i in 70:
		await frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			no_ar += 1
	Input.action_release("right")
	check(p.position.y == 192.0 and no_ar == 0, "escada: sobe 3 blocos andando, sem sair do chao (%s, %d no ar)" % [p.position, no_ar])
	reset_player(Vector2(772, 192))
	Input.action_press("right")
	no_ar = 0
	for i in 70:
		await frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			no_ar += 1
	Input.action_release("right")
	check(p.position.y == 240.0 and no_ar == 0, "e desce do outro lado sem cair (%s, %d no ar)" % [p.position, no_ar])
	print("-- chave e porta trancada")
	var porta: Node2D = node("Mecanicas/Porta1")
	check(Game.partida.keys == 0 and porta.trancada and not porta.is_open, "comeca sem chave e com a porta trancada")
	reset_player(Vector2(984, 192))
	await frames(3)
	check(Game.partida.keys == 1, "pega a chave no ressalto")
	reset_player(Vector2(1042, 240))
	Input.action_press("right")
	await frames(30)
	Input.action_release("right")
	await frames(30)
	check(porta.is_open and Game.partida.keys == 0, "a chave abre a porta trancada")
	print("-- caixa na placa")
	var porta_placa: Node2D = node("Mecanicas/PortaPlaca")
	var caixa: Caixa = node("Itens/Caixa1")
	check(not porta_placa.is_open, "porta da placa fechada")
	caixa.position = Vector2(1480, 240)
	await frames(40)
	check(porta_placa.is_open, "a caixa na placa segura a porta aberta")
	print("-- fim da fase: a placa com seta")
	var ex: Node2D = node("Itens/Saida")
	check(ex.sentido() == 1 and ex.is_in_group("luz") and ex.luzes().size() == 1,
		"a saida e a placa com seta para a direita, com luz propria")
	reset_player(ex.position + Vector2(-24, 0))
	Input.action_press("right")
	for i in 30:
		await frames(1)
		if p.corpo.player_state == "saindo":
			break
	Input.action_release("right")
	await frames(1)
	var t_saida := Game.partida.level_elapsed_seconds
	check(p.corpo.player_state == "saindo" and Game.partida.saindo, "passou da placa: o pato para de obedecer e segue sozinho")
	var x_saida := p.position.x
	var x_ant := x_saida
	var nunca_volta := true
	Input.action_press("left")
	for i in 30:
		await frames(1)
		nunca_volta = nunca_volta and p.position.x >= x_ant
		x_ant = p.position.x
	Input.action_release("left")
	check(nunca_volta and p.position.x > x_saida + 10.0,
		"segurar ESQUERDA nao faz ele voltar: segue andando (x %.0f -> %.0f)" % [x_saida, p.position.x])
	var quadros_saida := 30
	for i in 400:
		await frames(1)
		quadros_saida += 1
		if Game.estado.game_state == "complete":
			break
	check(quadros_saida >= CaminhadaPato.SAIDA_MIN and quadros_saida <= CaminhadaPato.SAIDA_MAX + 5,
		"a saida dura entre SAIDA_MIN e SAIDA_MAX quadros (%d)" % quadros_saida)
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase4"), "ele sai da tela e a fase termina")
	check(absf(Game.partida.level_elapsed_seconds - t_saida) < 0.05, "o relogio da fase para durante a caminhada")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "corredor leva a sala do trono")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase5()


func _test_fase5() -> void:
	print("-- fase 6: a sala do trono (duelo com o Rei Gaviao)")
	check(Game.estado.current_level_name == "fase5" and Game.partida.total_collectibles == 3, "sala do trono carregada com 3 flores")
	Game.progresso.chave_rei = false
	var boss: Node2D = node("Entidades/Gaviao")
	var arena: ArenaChefe = node("Mecanicas/ArenaChefe")
	check(boss.duelo and boss.max_hp == 5, "o duelo tem 5 golpes")
	await _confere_chegada(Vector2(72, 240))
	_parar_inimigos()
	var ex: Node2D = node("Itens/Saida")
	reset_player(ex.position + Vector2(4, 0))  # ja passou da placa
	await frames(10)
	check(Game.estado.game_state == "playing" and player().corpo.player_state == "alive" and not Game.legendas.fila.is_empty(),
		"sem a chave dourada a saida nao leva adiante (e avisa)")
	Game.legendas.pular_todas()
	print("-- depois do Rei, uma pequena subida ate a saida")
	reset_player(Vector2(1578, 240))
	var sub := await andar_ate(KEY_RIGHT, func(): return player().position.x >= 1700.0, 120)
	check(ex.position.y == 192.0 and player().position.y == 192.0 and sub["no_ar"] == 0,
		"escada de 3 degraus depois da arena ate o patamar da placa (%s, %d no ar)" % [player().position, sub["no_ar"]])
	Game.legendas.pular_todas()
	print("-- falas antes do duelo")
	reset_player(Vector2(1260, 240))
	for i in 150:
		if boss.corpo.state == "fala":
			break
		await frames(1)
	var fala: String = Game.legendas.atual().get("texto", "")
	check(boss.corpo.state == "fala" and not boss.harmful() and fala.begins_with("REI GAVIÃO"),
		"o Rei fala antes do duelo, na caixa de texto (%s)" % fala)
	await _test_dialogo(boss)
	check(await _falas_ate(func(): return boss.corpo.state == "voo", 900), "depois das falas o duelo comeca")
	print("-- so mergulhos; tonto depois de cada um")
	Game.partida.debug_invincible = true
	var seen := {}
	for i in 900:
		await frames(1)
		seen[boss.corpo.state] = true
		if boss.corpo.state == "atordoado":
			break
	Game.partida.debug_invincible = false
	check(boss.corpo.state == "atordoado" and boss.position.y == 232.0 and not seen.has("investida") and seen.has("mergulho"),
		"mergulho e ele fica atordoado no chao, sem investida (%s)" % [seen.keys()])
	print("-- duelo: o pisao vale tambem no meio do mergulho")
	boss._hurt_until = -1
	boss.position = Vector2(1376, 180)
	boss.corpo.vel = Vector2(0, 4)
	boss.ciclo.force_state("mergulho", 999)
	reset_player(Vector2(1376, 167))
	player().corpo.spdv = 6.0
	await frames(4)
	check(boss.hp == 4 and boss.corpo.state == "subida" and Game.partida.player_lives == Game.partida.max_lives,
		"pisar no Rei mergulhando tira 1 e ele levanta voo (hp %d, %s)" % [boss.hp, boss.corpo.state])
	boss.hp = 5
	Game.partida.boss_hp = 5
	await frames(30)
	for k in 5:
		if not is_instance_valid(boss) or boss.corpo.state == "fuga":
			break
		boss._hurt_until = -1
		boss.position = Vector2(1376, 232)
		boss.ciclo.force_state("atordoado", 999)
		reset_player(Vector2(1376, 198))
		player().corpo.spdv = 2.0
		await frames(14)
		if k == 0:
			check(is_instance_valid(boss) and boss.hp == 4 and boss.corpo.state == "subida", "1 golpe por mergulho: ele levanta voo")
			# piscando depois do golpe ele nao machuca: subir logo depois do pisao nao fere o pato
			await frames(20)
			check(Game.partida.player_lives == Game.partida.max_lives, "o Rei levantando voo depois do golpe nao machuca o pato")
	check(is_instance_valid(boss) and boss.corpo.state == "fuga" and boss.hp == 0,
		"5 golpes: o Rei desiste e foge (nao morre)")
	fala = Game.legendas.atual().get("texto", "")
	check(fala.begins_with("REI GAVIÃO"), "ele desafia o pato antes de ir (%s)" % fala)
	var chave: Node2D = null
	for i in 900:
		if Game.estado.dialogo_congelado:
			Game.legendas.pular_todas()
		await frames(1)
		chave = get_tree().get_first_node_in_group("chave_rei")
		if (chave != null and chave.no_chao()) or Game.progresso.chave_rei:
			break  # (o pato pode estar bem embaixo e pegar a chave assim que ela pousa)
	check((chave != null and chave.no_chao()) or Game.progresso.chave_rei, "ele deixa cair a chave dourada")
	if is_instance_valid(chave):
		reset_player(chave.position)
	await frames(3)
	var cfg := ConfigFile.new()
	cfg.load(Game.progresso.save_path)
	check(Game.progresso.chave_rei and cfg.get_value("progress", "chave_rei", false), "o pato pega a chave dourada (fica no save)")
	for i in 900:
		if arena.ciclo.estado == "liberada":
			break
		if Game.estado.dialogo_congelado:
			Game.legendas.pular_todas()
		await frames(1)
	check(arena.ciclo.estado == "liberada" and (not is_instance_valid(boss) or boss.is_queued_for_deletion()),
		"o Rei voou para o topo e a saida da arena abriu")
	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase5"), "com a chave a escadaria conclui a fase 6")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase6()


## Passa as falas que esperam o jogador (como quem aperta PULO duas vezes: completa e passa)
## ate cond() ou n quadros. Devolve se cond() ficou verdadeira.
func _falas_ate(cond: Callable, n := 600) -> bool:
	for i in n:
		if cond.call():
			return true
		if Game.estado.dialogo_congelado:
			Game.legendas.avancar()
			Game.legendas.avancar()
		await frames(1)
	return cond.call()


## Caixa de texto das falas (game.gd/ui.gd): letra a letra, espera a tecla, congela a fase, a
## tecla que passa a fala nao vira pulo e a pausa no meio da fala nao solta a fase.
func _test_dialogo(boss: Node2D) -> void:
	print("-- caixa de texto: falas esperam a tecla e congelam a fase")
	var p := player()
	var l: Dictionary = Game.legendas.atual()
	check(l.get("espera", false) and Game.estado.dialogo_congelado and get_tree().paused,
		"a fala do Rei espera o jogador e a fase congela")
	check(MolduraCaixa.tema_da_cena(get_tree()) == MolduraCaixa.PEDRA, "na torre a caixa de texto e de pedra")
	var pos0 := p.position
	var l0: float = l["letras"]
	await frames(10)
	var l1: float = Game.legendas.atual()["letras"]
	check(l1 > l0, "o texto aparece letra a letra (%.1f -> %.1f)" % [l0, l1])
	await frames(30)
	check(p.position == pos0 and boss.corpo.state == "fala", "com a fala na tela nada anda")
	# pausa no meio da fala: continua congelada e a maquina de escrever para
	Game.estado.game_state = "pause"
	Game.estado.atualizar_pausa()
	var lp: float = Game.legendas.atual()["letras"]
	await frames(10)
	Game.estado.game_state = "settings"
	await frames(10)
	check(Game.estado.dialogo_congelado and float(Game.legendas.atual()["letras"]) == lp,
		"na pausa (e nas configuracoes) a fala segue congelada e nao escreve")
	Game.estado.game_state = "playing"
	Game.estado.atualizar_pausa()
	check(get_tree().paused and Game.estado.dialogo_congelado, "voltando da pausa a fase continua congelada pela fala")
	var texto: String = Game.legendas.atual()["texto"]
	var total := MaquinaEscrever.total_letras(Game.legendas.linhas(Game.legendas.atual()))
	Game.legendas.atual()["letras"] = 1.0
	Game.legendas.avancar()
	check(Game.legendas.atual().get("texto", "") == texto and int(Game.legendas.atual()["letras"]) == total,
		"a primeira tecla completa o texto")
	var y0 := p.position.y
	await press_key(KEY_SPACE)
	check(Game.legendas.atual().get("texto", "") != texto, "a segunda tecla passa a fala")
	await frames(5)
	check(p.position.y == y0 or boss.corpo.state == "fala", "o PULO que passou a fala nao faz o pato pular (y %.0f -> %.0f)" % [y0, p.position.y])


func park_birds() -> void:
	for b in get_tree().get_nodes_in_group("ave"):
		b.set_physics_process(false)
		b.position = Vector2(-500, -500)


## Coloca uma rajada no comeco da calmaria (ou da rajada, com blowing).
func set_gust(path: String, blowing: bool) -> void:
	var v: Node2D = node(path)
	v._t = 0 if blowing else v.tempo_ligado
	if not blowing:
		v._empurra = 0.0  # (a rampa do vento suave: nao herda o empurrao de antes)


func grounded() -> bool:
	var p := player()
	return Solids.hits(Solids.snapshot(get_tree()), Rect2(p.position.x - 7.0, p.position.y, 15.0, 1.0))


## "Robo" que corre para um lado e pula sempre que o chao acaba logo a frente. Para ao
## passar de stop_x (se dado) e espera pousar.
func run_and_hop(key: Key, n: int, stop_x := NAN) -> void:
	var d := 1.0 if key == KEY_RIGHT else -1.0
	key_event(key, true)
	for i in n:
		var p := player()
		if not is_nan(stop_x) and (p.position.x - stop_x) * d >= 0.0:
			break
		var ahead := Solids.hits(Solids.snapshot(get_tree()),
			Rect2(p.position.x + d * 12.0, p.position.y, 2.0, 1.0))
		if grounded() and not ahead:
			key_event(KEY_SPACE, true)
			await frames(1)
			key_event(KEY_SPACE, false)
		else:
			await frames(1)
	key_event(key, false)
	for i in 60:
		await frames(1)
		if grounded():
			break
	await get_tree().process_frame  # a soltura (ja enviada) chega no quadro de processo
	await frames(2)


## Pulo duplo mirando o ponto (tx, topo ty): anda para o alvo e para em cima dele.
func hop_to(tx: float, ty: float, n := 60) -> void:
	var held := 0
	for i in n:
		if i == 1 or i == 15:
			key_event(KEY_SPACE, true)
		var dx := tx - player().position.x
		var want := 0
		if absf(dx) > 2.0:
			want = 1 if dx > 0.0 else -1
		if want != held:
			if held != 0:
				key_event(KEY_RIGHT if held > 0 else KEY_LEFT, false)
			if want != 0:
				key_event(KEY_RIGHT if want > 0 else KEY_LEFT, true)
			held = want
		await frames(1)
		if i == 1 or i == 15:
			key_event(KEY_SPACE, false)
		if i > 20 and grounded() and absf(player().position.y - ty) < 0.5 and want == 0:
			break
	if held != 0:
		key_event(KEY_RIGHT if held > 0 else KEY_LEFT, false)
	await frames(2)


## Itens comuns das fases da torre geradas: tochas de parede (decoracao tipo Tocha, que da luz)
## e o piso com tapete (linha 11 do tileset de pedra).
func _confere_torre() -> void:
	var tochas := get_tree().get_nodes_in_group("luz").filter(
		func(n: Node) -> bool: return n is Decoracao and (n as Decoracao).tipo == TipoDecoracao.TOCHA)
	check(tochas.size() >= 1 and (tochas[0].luzes() as Array).size() == 1,
		"%s: tochas de parede acesas (%d)" % [Game.estado.current_level_name, tochas.size()])
	var terreno: TileMapLayer = node("Terreno")
	var tapete := terreno.get_used_cells().filter(func(c): return terreno.get_cell_atlas_coords(c).y == 11)
	check(tapete.size() >= 4, "%s: piso com tapete no fim (%d blocos)" % [Game.estado.current_level_name, tapete.size()])


## Decoracao nova da torre (tipos 24..36 de decoracao.gd, revisao_34): cenario cheio, nada
## colide, as velas/candelabros/janelas acendem e toda peca tem a arte.
func _confere_decor_torre(minimo: int) -> void:
	var Spr = load("res://scripts/nucleo/sprites.gd")
	var decor := get_tree().current_scene.get_node("Decoracao").find_children("*", "Node2D", true, false).filter(
		func(n: Node) -> bool: return n is Decoracao and (n as Decoracao).tipo >= TipoDecoracao.ESTANTE)
	var tipos := {}
	var acesas := 0
	var com_arte := true
	var solidas := 0
	for d in decor:
		tipos[d.tipo] = true
		if d.is_in_group("luz") and not (d.luzes() as Array).is_empty():
			acesas += 1
		if d.tipo in TorreDecoracao.TORRE_CHAO:
			com_arte = com_arte and Spr.has_art(TorreDecoracao.TORRE_CHAO[d.tipo][0])
		elif d.tipo in TorreDecoracao.TORRE_PAREDE:
			com_arte = com_arte and Spr.has_art(TorreDecoracao.TORRE_PAREDE[d.tipo][0])
		if d.is_in_group("solid"):
			solidas += 1
	check(decor.size() >= minimo and tipos.size() >= 6,
		"%s: cenario cheio com a decoracao da torre (%d pecas, %d tipos)" % [Game.estado.current_level_name, decor.size(), tipos.size()])
	check(acesas >= 1 and com_arte and solidas == 0,
		"%s: velas/candelabros/janelas acendem (%d), toda peca tem arte e nada colide" % [Game.estado.current_level_name, acesas])


## Segura uma tecla ate cond() ou n quadros. Devolve um resumo do caminho: quadros "no_ar" (sem
## chao embaixo), as camadas de lance pisadas e se ficou na frente da escada em algum momento.
func andar_ate(key: Key, cond: Callable, n: int) -> Dictionary:
	var p := player()
	var r := {"no_ar": 0, "camadas": {}, "frente": false, "min_y": p.position.y}
	key_event(key, true)
	for i in n:
		await frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			r["no_ar"] += 1
		if p.colisao.fino_camada != null:
			r["camadas"][String(p.colisao.fino_camada.name)] = true
		r["frente"] = r["frente"] or p.colisao.na_frente
		r["min_y"] = minf(r["min_y"], p.position.y)
		if cond.call():
			break
	key_event(key, false)
	await get_tree().process_frame
	await frames(2)
	return r


## BAIXO + PULO (segura BAIXO, toca PULO) e espera n quadros. Devolve colisao.fino_ignora logo depois.
func baixo_pulo(n: int) -> int:
	key_event(KEY_DOWN, true)
	await press_key(KEY_SPACE)
	var ignora: int = player().colisao.fino_ignora
	await frames(n)
	key_event(KEY_DOWN, false)
	await get_tree().process_frame
	await frames(2)
	return ignora


func _test_fase6() -> void:
	print("-- fase 7: a escadaria (escadas vai-e-volta de degraus finos)")
	check(Game.estado.current_level_name == "fase6" and Game.partida.total_collectibles == 4, "a escadaria carregada com 4 flores")
	check(node("Parallax").hora == 4 and node("Luz").ambiente().r < 0.66, "noite, mais escura")
	var fundo: TileMapLayer = node("EscadasFundo")
	check(fundo.z_index == -790 and fundo.is_in_group("solid_tiles")
		and get_tree().current_scene.get_node_or_null("EscadasFrente") == null,
		"escadas vai-e-volta numa camada so, atras do pato (-790), sem lances cruzados")
	_confere_torre()
	var sujos := []
	for d: Array in (node("Ambiente") as Ambiente).detalhes.lista:
		var pd: Vector2 = d[0]
		var cel := Vector2i(floori(pd.x / 16.0), floori((pd.y + 8.0) / 16.0))
		if str(d[1]) in ["teia", "musgo_pendurado"]:
			cel.y = floori((pd.y - 8.0) / 16.0)
		for l: TileMapLayer in [fundo, node("Terreno")]:
			var td := l.get_cell_tile_data(cel)
			if td != null and td.get_custom_data("fino"):
				sujos.append(d)
	check(sujos.is_empty(), "sem musgo, entulho nem teia nos degraus finos (%d)" % sujos.size())
	_confere_decor_torre(20)
	await _confere_chegada(Vector2(56, 1216))
	park_birds()
	var p := player()
	var z0 := p.z_index
	var vidas := Game.partida.max_lives

	print("-- chao livre embaixo das escadas")
	reset_player(Vector2(100, 1216))
	var flores := Game.partida.current_collectibles
	var r := await andar_ate(KEY_RIGHT, func(): return p.position.x >= 400.0, 200)
	check(p.position.x >= 400.0 and r["min_y"] == 1216.0, "anda pelo chao sem esbarrar em nada (menor y %.0f)" % r["min_y"])
	check(Game.partida.current_collectibles == flores + 1, "e pega a flor do chao")

	print("-- subir um lance fino andando")
	reset_player(Vector2(200, 1216))
	r = await andar_ate(KEY_RIGHT, func(): return p.position.x >= 562.0, 200)
	check(p.position.y == 1136.0 and r["no_ar"] == 0 and Game.partida.player_lives == vidas,
		"sobe o 1o lance ate o patamar sem sair do chao (%s, %d no ar)" % [p.position, r["no_ar"]])
	check(r["camadas"].keys() == ["EscadasFundo"] and not r["frente"] and p.z_index == z0,
		"uma camada so: o pato nunca passa para a frente da escada (camadas %s)" % [r["camadas"].keys()])

	print("-- virar no patamar e subir o lance de cima")
	reset_player(Vector2(600, 1136))
	await hold(KEY_RIGHT, 20)
	var z_sempre := true
	key_event(KEY_LEFT, true)
	for i in 160:
		await frames(1)
		z_sempre = z_sempre and p.z_index == z0
		if p.position.y <= 1056.0 and p.position.x <= 527.0:
			break
	key_event(KEY_LEFT, false)
	await get_tree().process_frame
	await frames(2)
	check(p.position.y == 1056.0 and Game.partida.player_lives == vidas and z_sempre,
		"vira no patamar e sobe o lance de cima, para a esquerda (%s)" % [p.position])
	reset_player(Vector2(562, 1136))
	r = await andar_ate(KEY_RIGHT, func(): return false, 30)
	check(r["min_y"] == 1136.0 and p.position.y == 1136.0,
		"andando no patamar ate a parede o pato nao sobe no lance de cima (menor y %.0f)" % r["min_y"])
	reset_player(Vector2(544, 1144))  # de pe no 1o lance
	await frames(2)
	var y_pico := p.position.y
	var bateu := false
	key_event(KEY_SPACE, true)
	for i in 50:
		await frames(1)
		if i == 2:
			key_event(KEY_SPACE, false)
		y_pico = minf(y_pico, p.position.y)
		bateu = bateu or Solids.hits(Solids.snapshot(get_tree()), p.get_mask())
	key_event(KEY_SPACE, false)
	await frames(2)
	check(y_pico > 1064.0 + 16.0 and p.position.y == 1144.0 and not bateu,
		"pulando no lance o pato nao bate a cabeca no lance de cima (pico %.0f, y %.0f)" % [y_pico, p.position.y])

	print("-- BAIXO + PULO desce pelos degraus finos")
	reset_player(Vector2(568, 1060))
	await frames(30)
	check(p.position.y == 1088.0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0),
		"caindo de cima o pato pousa no degrau fino do 2o lance (y=%.0f)" % p.position.y)
	var ignora := await baixo_pulo(50)
	check(ignora > 0 and p.position.y == 1136.0 and Game.partida.player_lives == vidas,
		"BAIXO + PULO no degrau desce ate o patamar de baixo (y=%.0f)" % p.position.y)
	reset_player(Vector2(568, 1136))
	await frames(5)
	await baixo_pulo(60)
	check(p.position.y == 1216.0 and Game.partida.player_lives == vidas, "e do patamar fino ao chao (80 px) sem dano (y=%.0f)" % p.position.y)
	key_event(KEY_DOWN, true)
	await press_key(KEY_SPACE)
	await frames(3)
	key_event(KEY_DOWN, false)
	check(p.position.y < 1216.0, "no chao de pedra BAIXO + PULO e pulo normal")
	await frames(60)

	print("-- caixas e degraus finos")
	var box: Caixa = CaixaScene.instantiate()
	box.position = Vector2(568, 1106)
	node("Itens").add_child(box)
	await frames(60)
	check(box.position.y == 1136.0 and box.corpo.state == "idle", "caixa solta acima do patamar fino pousa nele (y=%.0f)" % box.position.y)
	box.position = Vector2(568, 1180)
	box.corpo.state = "thrown"
	box.corpo.vel = Vector2(0, -6)
	var box_min: float = box.position.y
	for i in 90:
		await frames(1)
		box_min = minf(box_min, box.position.y)
		if box.corpo.state == "idle":
			break
	check(box_min > 1104.0 and box_min < 1120.0 and box.position.y == 1136.0 and box.corpo.state == "idle",
		"caixa arremessada de baixo atravessa o patamar e pousa nele na volta (menor y %.0f)" % box_min)
	box.queue_free()
	await frames(1)

	print("-- aves atravessam os degraus finos")
	var snap := Solids.snapshot(get_tree())
	check(not Solids.hits(snap, Rect2(560, 1136, 16, 8)) and Solids.line_clear(snap, Vector2(568, 1100), Vector2(568, 1180)),
		"Solids.hits e line_clear deixam passar pelo patamar fino")
	check(Solids.hits_pe(snap, Rect2(560, 1136, 16, 1), 1136.0), "quem pisa (hits_pe) encontra o patamar")

	print("-- pedra que cai no patamar")
	var pedra: Node2D = node("Mecanicas/Pedra1")
	reset_player(Vector2(592, 976))
	await frames(5)
	check(pedra.state == "tremendo" and pedra.is_in_group("solid"), "pisou: a pedra treme e ainda segura")
	await frames(30)
	check(pedra.state == "caindo" and not pedra.is_in_group("solid"), "depois de meio segundo ela cai")
	await frames(60)
	check(p.position.y >= 1100.0 and p.position.y <= 1124.0 and Game.partida.player_lives == vidas - 1,
		"o pato cai no 2o lance e a queda alta machuca (y=%.0f)" % p.position.y)
	await frames(120)
	check(pedra.state != "caindo" and pedra.is_in_group("solid"), "a pedra volta para o lugar")

	print("-- passarela com pedras sobre o vao")
	reset_player(Vector2(424, 896))
	await run_and_hop(KEY_LEFT, 140, 200.0)
	check(p.position.x <= 200.0 and p.position.y == 896.0 and Game.partida.player_lives == vidas,
		"pedras que caem atravessam o vao da passarela (%s)" % [p.position])

	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase6"), "saida conclui a escadaria")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase7()


func _test_fase7() -> void:
	print("-- fase 8: vento forte (escadas vai-e-volta com rajadas e correntes)")
	check(Game.estado.current_level_name == "fase7" and Game.partida.total_collectibles == 4, "vento forte carregada com 4 flores")
	check(node("EscadasFundo") != null and get_tree().current_scene.get_node_or_null("EscadasFrente") == null,
		"escadas vai-e-volta numa camada so")
	check(get_tree().get_nodes_in_group("dica").size() == 1, "uma placa so (avisa da pedra solta)")
	_confere_torre()
	_confere_decor_torre(15)
	var rajadas := get_tree().get_nodes_in_group("vento").filter(func(v): return v.direcao != 2)
	check(rajadas.size() >= 4 and rajadas.all(func(v): return v.forca <= 0.5 and v.aceleracao > 0.0 and v.aceleracao < 0.1)
		and rajadas[0].ARTE == "vento_fino", "vento mais suave: rajadas de forca 0,5 que crescem aos poucos, riscos finos")
	await _confere_chegada(Vector2(56, 1440))
	park_birds()
	var p := player()
	var vidas := Game.partida.max_lives

	print("-- rajada contra no lance")
	set_gust("Mecanicas/Rajada1", false)
	reset_player(Vector2(56, 1440))
	await hold(KEY_RIGHT, 40)
	var calma := p.position
	set_gust("Mecanicas/Rajada1", true)
	reset_player(Vector2(56, 1440))
	await hold(KEY_RIGHT, 40)
	# vento suave (forca 0,5 com rampa): atrasa uns 10 px em 40 quadros, mas atrasa
	check(calma.y < 1440.0 and p.position.x < calma.x - 8.0 and p.position.y > calma.y,
		"contra a rajada o pato sobe menos o lance (calma %s, rajada %s)" % [calma, p.position])
	set_gust("Mecanicas/Rajada1", false)
	reset_player(Vector2(56, 1440))
	var r := await andar_ate(KEY_RIGHT, func(): return p.position.x >= 178.0, 160)
	check(p.position.y == 1360.0 and r["no_ar"] == 0 and r["camadas"].keys() == ["EscadasFundo"],
		"na calmaria sobe o lance ate o patamar (%s, %d no ar)" % [p.position, r["no_ar"]])

	print("-- corrente 1")
	reset_player(Vector2(280, 1200))
	await frames(120)
	check(p.position.y < 992.0, "a corrente levanta o pato acima do patamar da torre D (y=%.0f)" % p.position.y)
	await hold(KEY_RIGHT, 30)
	await frames(30)
	check(p.position.y <= 992.0 and p.position.y >= 930.0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0)
		and Game.partida.player_lives == vidas,
		"sai da corrente no patamar (ou no lance logo acima) sem se machucar (%s)" % [p.position])

	print("-- rajada a favor no patamar")
	set_gust("Mecanicas/Rajada2", true)
	reset_player(Vector2(340, 992))
	await frames(20)
	check(p.position.x > 340.0, "a rajada empurra o pato parado para a direita (x=%.0f)" % p.position.x)
	set_gust("Mecanicas/Rajada2", false)

	print("-- BAIXO + PULO no 2o lance da torre D")
	reset_player(Vector2(440, 820))
	await frames(30)
	check(p.position.y == 848.0, "pousa no degrau fino do 2o lance (y=%.0f)" % p.position.y)
	await baixo_pulo(50)
	check(p.position.y == 896.0 and Game.partida.player_lives == vidas, "desce atraves do lance ate o patamar de baixo (y=%.0f)" % p.position.y)

	print("-- corrente 2 e a torre de cima")
	set_gust("Mecanicas/Rajada3", false)
	set_gust("Mecanicas/Rajada4", false)
	reset_player(Vector2(280, 608))
	await frames(120)
	check(p.position.y < 400.0, "a corrente 2 levanta o pato acima do patamar 25 (y=%.0f)" % p.position.y)
	await hold(KEY_LEFT, 30)
	await frames(20)
	check(p.position.y <= 400.0 and p.position.y > 340.0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0)
		and Game.partida.player_lives == vidas,
		"sai da corrente no patamar de cima (ou no lance logo acima) (y=%.0f)" % p.position.y)
	set_gust("Mecanicas/Rajada4", false)
	reset_player(Vector2(232, 400))
	r = await andar_ate(KEY_LEFT, func(): return p.position.x <= 88.0, 200)
	check(p.position.y == 320.0 and r["no_ar"] == 0, "sobe o lance da torre de cima ate o patamar da parede (%s)" % [p.position])
	r = await andar_ate(KEY_RIGHT, func(): return p.position.y <= 240.0, 300)
	check(p.position.y == 240.0 and r["no_ar"] == 0, "na calmaria sobe a torre de cima ate o topo (%s, %d no ar)" % [p.position, r["no_ar"]])

	print("-- salao embaixo da torre D (desvio com vida e flor)")
	set_gust("Mecanicas/Rajada1", false)
	reset_player(Vector2(200, 1440))
	Game.partida.player_lives = 2
	var flores := Game.partida.current_collectibles
	r = await andar_ate(KEY_RIGHT, func(): return p.position.x >= 440.0, 200)
	check(r["min_y"] == 1440.0 and p.position.x >= 440.0, "pelo chao passa pela passagem do pilar (menor y %.0f)" % r["min_y"])
	check(Game.partida.player_lives == 3 and Game.partida.current_collectibles == flores + 1, "e pega a vida e a flor do salao")

	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase7"), "saida conclui vento forte")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase8()


func _test_fase8() -> void:
	print("-- fase 9 (o poco alto: tudo junto e o portao do topo)")
	check(Game.estado.current_level_name == "fase8" and Game.partida.total_collectibles == 4, "fase 9 carregada com 4 flores")
	park_birds()
	await frames(5)
	set_gust("Mecanicas/Rajada1", false)
	reset_player(Vector2(120, 576))
	await run_and_hop(KEY_RIGHT, 125, 370.0)
	check(Game.partida.keys == 1 and player().position.y == 576.0, "vaos na calmaria e chave 1 (x=%.0f)" % player().position.x)
	await hold(KEY_RIGHT, 50)
	check(node("Mecanicas/Porta1").is_open, "chave 1 abre a porta 1")
	reset_player(Vector2(440, 576))
	await run_and_hop(KEY_RIGHT, 110, 672.0)
	check(player().position.x >= 660.0 and player().position.y == 576.0, "pedras sobre o poco (%s)" % player().position)
	reset_player(Vector2(712, 576))
	await frames(120)
	await hold(KEY_LEFT, 25)
	await frames(10)
	check(player().position.y == 384.0, "corrente 1 leva ao andar 1")
	set_gust("Mecanicas/Rajada2", false)
	reset_player(Vector2(520, 384))
	await run_and_hop(KEY_LEFT, 150, 280.0)
	check(player().position.x < 290.0 and player().position.y == 384.0, "pedras com a rajada calma (%s)" % player().position)

	print("-- o Rei passa e provoca (climax)")
	var rei: Node2D = node("Entidades/ReiPassagem")
	check(rei.estado == "espera" and not Game.audio.musica_tensa_ligada, "antes do alto o Rei espera e a musica e a normal")
	reset_player(Vector2(40, 384))
	await frames(120)
	await hold(KEY_RIGHT, 30)
	await frames(40)
	check(player().position.y == 192.0, "corrente 2 leva ao alto (%s)" % player().position)
	for i in 60:
		if rei.estado != "espera":
			break
		await frames(1)
	check(rei.estado != "espera" and Game.audio.musica_tensa_ligada and player().corpo.player_state == "auto",
		"pisou no alto: musica tensa, o pato para e o Rei vem (%s)" % rei.estado)
	for i in 200:
		if rei.estado == "fala":
			break
		await frames(1)
	check(rei.estado == "fala" and rei.visible and Game.legendas.atual().get("texto", "").begins_with("REI GAVIÃO"),
		"o Rei para no alto da sala e provoca o pato")
	check(await _falas_ate(func(): return rei.estado == "fim", 400), "depois da fala ele some para o alto")
	await frames(5)
	check(player().corpo.player_state == "alive" and not rei.visible, "o pato volta a obedecer")

	print("-- chave 2 e o portao do topo (sem rota por fora)")
	var portao: PortaoTopo = node("Mecanicas/PortaoTopo")
	reset_player(Vector2(152, 192))
	await frames(3)
	check(Game.partida.keys == 1, "chave 2 no alto, antes do portao")
	var snap := Solids.snapshot(get_tree())
	var parede := true
	for y in range(8, 128, 8):
		parede = parede and Solids.hits(snap, Rect2(portao.position.x - 2.0, y, 4, 4))
	check(parede and portao.is_in_group("solid") and portao.get_rect().has_area(),
		"o portao fechado e solido e a parede vai ate o teto: nao ha rota por cima")
	reset_player(Vector2(180, 192))
	await run_and_hop(KEY_RIGHT, 160, 572.0)
	check(player().position.x > 560.0 and player().position.y == 192.0, "vento a favor: pedras sobre o vao enorme (%s)" % player().position)
	Game.partida.keys = 0
	reset_player(portao.position + Vector2(-40, 0))
	await hold(KEY_RIGHT, 40)
	check(portao.folhas.estado == "fechado" and player().position.x < portao.position.x - 24.0
		and Game.legendas.atual().get("texto", "").contains("TRANCADO"), "sem chave o portao nao abre (e avisa)")
	Game.legendas.pular_todas()

	print("-- musica tensa volta ao normal no dano")
	for i in 300:
		if Game.audio.musica_tensa_ligada:
			break
		await frames(1)
	check(Game.audio.musica_tensa_ligada, "no alto com o portao fechado a musica fica tensa")
	player().dano.reaparecer(true)
	await frames(3)
	check(not Game.audio.musica_tensa_ligada and rei._calma > 0, "levou dano/morreu: a musica volta ao normal")
	reset_player(Vector2(600, 192))

	print("-- portao do topo em 1o plano (sem placa de saida visivel)")
	var saida9: Node2D = node("Itens/Saida")
	check(saida9.invisivel and not saida9.is_in_group("luz") and saida9.is_in_group("exit"),
		"a placa de saida da fase 9 fica escondida (o portao e a saida)")
	var frente: Node2D = portao.get_node_or_null("Frente")
	check(portao.lado_frente() == 1 and frente != null and frente.z_index == -490 and not frente.z_as_relative
		and frente.z_index > player().get_parent().z_index and is_equal_approx(portao.frente.muro_largura(), 32.0),
		"o portao do topo tem a frente na frente do pato e o muro ate a borda")
	var fundo9: Polygon2D = node("FundoPortao")
	check(fundo9 != null and fundo9.z_index < player().get_parent().z_index
		and Rect2(fundo9.polygon[0], Vector2.ZERO).expand(fundo9.polygon[2]) == Rect2(736, 128, 32, 64),
		"atras do portao o fundo e escuro ate a borda da sala")
	check(is_equal_approx(node("Mecanicas/Rajada1").forca, 0.5) and node("Entidades/GaviaoExtra3").altura_voo == 0.0,
		"fase 9: rajada mais fraca e o gaviaozinho da saida da corrente fica no alto")

	print("-- com a chave o portao abre e a fase termina nele")
	Game.partida.keys = 1
	reset_player(portao.position + Vector2(-40, 0))
	var viu := {}
	key_event(KEY_RIGHT, true)
	for i in 600:
		await frames(1)
		viu[portao.folhas.estado] = true
		if i == 20:
			key_event(KEY_RIGHT, false)
		if Game.estado.game_state == "complete":
			break
	key_event(KEY_RIGHT, false)
	check(viu.has("chave") and viu.has("destrancando") and viu.has("abrindo"),
		"a chave voa ate a fechadura, destranca e as folhas abrem (%s)" % [viu.keys()])
	check(Game.partida.keys == 0 and not Game.audio.musica_tensa_ligada, "a chave foi usada e a musica voltou ao normal")
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase8"), "o pato atravessa o portao e a fase 9 termina")
	check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 9 leva a fase final")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_level()
	await _test_fase_final()


## Espera o chefe chegar num estado (ate n frames). Devolve se chegou.
func wait_boss(boss: Node2D, s: String, n := 600) -> bool:
	for i in n:
		if not is_instance_valid(boss) or boss.corpo.state == s:
			return is_instance_valid(boss)
		await frames(1)
	return false


## Fase 10: a arena e a da luta final de antes, deslocada (tools/fases/fases_torre.py).
const OX := 1328.0
const OY := 32.0


func A(x: float, y: float) -> Vector2:
	return Vector2(x + OX, y + OY)


func _test_fase_final() -> void:
	print("-- fase final (chefe gaviao)")
	check(Game.estado.current_level_name == "fase_final" and Game.partida.total_collectibles == 3, "fase final carregada com 3 flores")
	print("-- fase 10: o corredor e a porta grande")
	var porta: Node2D = node("Mecanicas/PortaGrande")
	var arena0: ArenaChefe = node("Mecanicas/ArenaChefe")
	Game.progresso.chave_rei = false
	var portao: PortaoTopo = node("Mecanicas/PortaoTopo")
	check(portao.modo == 1 and portao.folhas.estado == "aberto", "a fase 10 comeca no portao do topo, aberto")
	check(portao.lado_frente() == -1 and is_equal_approx(portao.frente.muro_largura(), 16.0)
		and portao.get_node("Frente").z_index == -490,
		"fase 10: a frente do portao e o lado da borda esquerda, de onde o pato sai")
	check(arena0.retangulo.position.x == 1472.0 + 48.0 and node("Entidades/Gaviao").limite_esq == 1488.0 + 48.0,
		"a arena final fica 3 blocos mais para a direita")
	await _confere_chegada(Vector2(104, 192))
	park_birds()
	print("-- fase 10: o portao fecha atras do pato (e nunca prende)")
	for i in 30:
		if portao.folhas.estado == "fechando":
			break
		await frames(1)
	check(portao.folhas.estado == "fechando", "chegou: o portao comeca a fechar atras dele (%s)" % portao.folhas.estado)
	await hold(KEY_LEFT, 30)
	check(portao.folhas.estado in ["abrindo", "aberto"] and not portao.get_rect().intersects(player().get_mask()),
		"voltando para as folhas o portao abre de novo (%s)" % portao.folhas.estado)
	await hold(KEY_LEFT, 40)
	check(player().position.x >= 24.0 and player().corpo.player_state == "alive",
		"a trava do lado de fora nao deixa o pato sair da sala (x=%.0f)" % player().position.x)
	var r0 := await andar_ate(KEY_RIGHT, func(): return player().position.x > 96.0, 120)
	for i in 200:
		if portao.folhas.estado == "fechado":
			break
		await frames(1)
	check(portao.folhas.estado == "fechado" and portao.folhas.quadro() == 8 and not portao.get_rect().intersects(player().get_mask()),
		"longe das folhas ele fecha de vez, com o pato do lado de dentro (%s)" % portao.folhas.estado)
	check(not porta.aberta() and Game.sala.camera_limit.has_area() and Game.sala.camera_limit.end.x <= porta.position.x + 12.5,
		"porta grande fechada: a camera nao mostra o outro lado")
	reset_player(porta.position + Vector2(-40, 0))
	Input.action_press("right")
	await frames(30)
	Input.action_release("right")
	check(not porta.aberta() and player().position.x < porta.position.x - 12.0
		and Game.legendas.atual().get("texto", "").contains("TRANCADA"), "sem a chave dourada a porta nao abre (e avisa)")
	Game.legendas.pular_todas()
	Game.progresso.chave_rei = true
	reset_player(porta.position + Vector2(-40, 0))
	Input.action_press("right")
	await frames(20)
	Input.action_release("right")
	check(porta.estado == "abrindo" and player().corpo.player_state == "auto", "com a chave: a fechadura gira e a porta abre")
	for i in 400:
		if arena0.ciclo.estado != "aberta":
			break
		await frames(1)
	check(porta.aberta() and arena0.ciclo.estado != "aberta" and player().position.x > porta.position.x + 48.0,
		"o pato entra sozinho e a arena do Rei fecha")
	var boss0: Node2D = node("Entidades/Gaviao")
	for i in 150:
		if boss0.corpo.state == "fala":
			break
		await frames(1)
	check(boss0.corpo.state == "fala" and Game.legendas.atual().get("texto", "").begins_with("REI GAVIÃO"),
		"fala curta do Rei antes da luta final")
	Game.legendas.pular_todas()
	Game.legendas.falas_automaticas = true  # (daqui em diante as falas do Rei passam sozinhas)
	reset_player(A(32, 160))  # volta para o corredor: a arena reabre e tudo recomeca
	await frames(3)
	var boss: Node2D = node("Entidades/Gaviao")
	# arena isolada (arena_chefe.gd): grade da torre na entrada e na saida, no lugar das portas
	var arena: ArenaChefe = node("Mecanicas/ArenaChefe")
	var entrada: PortaoArena = arena.portoes.entrada[0]
	var saida: PortaoArena = arena.portoes.saida[0]
	await frames(5)
	check(boss.corpo.state == "espera" and arena.ciclo.estado == "aberta" and entrada.aberto() and saida.aberto()
		and arena.tipo_portao == "torre", "gaviao espera; arena aberta com a grade da torre")
	check(boss.get_mask().size == Vector2(36, 22) and boss.sombra_largura() >= 38.0,
		"gaviao chefe grande e gordo (quadro 48, corpo 36x22)")

	print("-- comeco da luta")
	reset_player(A(248, 160))
	await frames(10)
	# a camera desliza ate o enquadramento da arena enquanto a grade desce (camera.gd)
	check(arena.ciclo.fechada() and Game.sala.camera_limit.has_area(),
		"pato na arena: ela fecha e prende a camera (x=%.0f)" % Game.sala.cam_pos.x)
	check(boss.corpo.state == "espera" and not entrada.aberto() and not saida.aberto(),
		"a grade desce na entrada e na saida antes da luta")
	for i in 80:
		if boss.corpo.state != "espera":
			break
		await frames(1)
	check(boss.corpo.state != "espera" and entrada.fechado() and saida.fechado() and boss.hp == 10,
		"grade fechada: a luta comeca (sem barra de vida no HUD)")
	check(Game.sala.cam_pos.x == 160.0 + OX, "grade fechada: camera ja presa na arena (x=%.0f)" % Game.sala.cam_pos.x)
	print("-- pato fora da arena: tudo volta ao comeco")
	reset_player(A(32, 160))
	await frames(3)
	check(arena.ciclo.estado == "aberta" and boss.corpo.state == "espera" and boss.hp == 10
		and not Game.sala.camera_limit.has_area() and entrada.aberto(),
		"reaparecer fora reabre a arena e reinicia o gaviao")
	reset_player(A(248, 160))
	for i in 90:
		if boss.corpo.state != "espera":
			break
		await frames(1)
	check(boss.corpo.state != "espera" and arena.ciclo.estado == "luta", "entrando de novo a luta recomeca")

	print("-- ciclo de ataques sozinho")
	Game.partida.debug_invincible = true
	var seen := {}
	for i in 2000:
		await frames(1)
		seen[boss.corpo.state] = true
		if boss.corpo.state == "atordoado":
			break
	Game.partida.debug_invincible = false
	check(seen.has("aviso") and seen.has("mergulho") and seen.has("subida") and seen.has("preparar")
		and seen.has("carga_aviso") and seen.has("investida") and seen.has("atordoado"),
		"mergulhos, investida e atordoado (%s)" % [seen.keys()])
	# gaviao maior: o centro para a 26 px da parede (208 + 26 / 496 - 26), cauda e bico fora da grade
	# (a caixa de reserva, no chao junto da grade da saida, tambem segura a investida)
	var c3: Caixa = node("Itens/Caixa3")
	check(absf(boss.position.x - (234.0 + OX)) < 2.0 or absf(boss.position.x - (470.0 + OX)) < 2.0
		or (boss.position.x < c3.position.x and c3.position.x - boss.position.x <= 20.0 and c3.position.y == 160.0 + OY),
		"a investida termina batendo numa parede ou na caixa de reserva (x=%.0f)" % boss.position.x)
	await frames(1)
	check(boss.position.y == 152.0 + OY and not boss.harmful() and boss.stompable, "atordoado no chao: nao machuca e pode ser pisado")

	print("-- mergulho e investida acertam o pato")
	# x=310: o mergulho do gaviao grande (32 px de largura) a 300 raspa o ressalto 240..288
	reset_player(A(310, 160))
	boss.position = A(310, 66)
	boss.ciclo.force_state("aviso", 1)
	await frames(60)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "mergulho acerta o pato parado")
	# o meio-bloco 240..288 (topo 112) e fino, de mao unica: o bico do mergulho atravessa
	boss.corpo.vel = Vector2(0, 4)
	boss.corpo.merg_t = 18.0
	var ponta: Rect2 = TiraGaviao.ponta_quadro(boss.mergulho.quadro_mergulho())
	if ponta.has_area():
		boss.corpo.dir = 1
		var nx := 264.0 + OX - roundf(ponta.get_center().x)
		var snap_g := Solids.snapshot(get_tree())
		var y_toca := 112.0 + OY - ponta.position.y - ponta.size.y
		check(not boss.mergulho.bico_bate(snap_g, Vector2(nx, y_toca + 1.0)) and not boss.mergulho.bico_bate(snap_g, Vector2(nx, y_toca + 6.0)),
			"o bico do mergulho atravessa o meio-bloco (degrau fino)")
		var fino_ok := true
		for cx in [15, 16, 17, 26, 27, 28]:  # meio-blocos da arena: colunas 15..17 e 26..28 (de A), linha 9
			var cel := Vector2i(cx + int(OX / 16.0), 9)
			fino_ok = fino_ok and (node("Terreno") as TileMapLayer).get_cell_atlas_coords(cel).y == 10
		check(fino_ok, "as plataformas da arena viraram meio-blocos (degraus finos, linha 10 do tileset)")
	reset_player(A(370, 160))
	boss.position = A(234, 151)
	boss.corpo.dir = 1
	boss.ciclo.force_state("carga_aviso", 1)
	await frames(60)
	check(Game.partida.player_lives == Game.partida.max_lives - 1, "investida acerta o pato no chao")
	reset_player(A(248, 112))  # em cima do ressalto
	boss.position = A(234, 151)
	boss.corpo.dir = 1
	boss.ciclo.force_state("carga_aviso", 1)
	await frames(90)
	check(Game.partida.player_lives == Game.partida.max_lives, "no ressalto a investida passa por baixo")
	check(boss.corpo.state == "atordoado", "e ele bate na parede do outro lado")

	print("-- pisao: vale nos ataques e no atordoado, nao com ele pairando no alto")
	boss.position = A(370, 90)
	boss.ciclo.force_state("aviso", 999)
	reset_player(A(370, 50))
	player().corpo.spdv = 3.0
	await frames(25)
	check(boss.hp == 10 and Game.partida.player_lives == Game.partida.max_lives - 1, "pular nele pairando (aviso) machuca o pato")
	for st in ["voo", "subida"]:
		boss._hurt_until = -1
		boss.position = A(370, 90)
		boss.ciclo.force_state(st, 999)
		reset_player(A(370, 66))
		player().corpo.spdv = 4.0
		await frames(2)
		var pisavel: bool = boss.stompable
		await frames(20)
		check(not pisavel and boss.hp == 10 and Game.partida.player_lives == Game.partida.max_lives - 1,
			"no '%s' (no alto) nao da para pisar: o pato se machuca" % st)
	# pisar durante a investida tira 1 e ele recua
	boss._hurt_until = -1
	boss.position = A(370, 151)
	boss.corpo.dir = 1
	boss.ciclo.force_state("investida", 999)
	boss.corpo.vel = Vector2(4.5, 0)
	reset_player(A(372, 138))
	player().corpo.spdv = 4.0
	await frames(6)
	check(boss.hp == 9 and boss.corpo.state == "subida" and boss.corpo.golpe_no_ataque and Game.partida.player_lives == Game.partida.max_lives,
		"pisar na investida tira 1 e ele levanta voo (hp %d, %s)" % [boss.hp, boss.corpo.state])
	check(boss.corpo.dives_left == boss.ritmo.dives(), "pisar na investida recomeca a serie de mergulhos")
	boss.corpo.state = "mergulho"
	boss._hurt_until = -1
	check(not boss.vida.pode_levar_golpe(), "so 1 golpe por ataque fora do atordoado")
	boss.hit(1)
	check(boss.hp == 9, "um 2o golpe no mesmo ataque nao conta")
	boss.corpo.state = "voo"
	boss.corpo.timer = 0
	await frames(1)
	check(boss.corpo.state == "aviso" and not boss.corpo.golpe_no_ataque, "o ataque seguinte volta a aceitar 1 golpe")
	# pisar durante o mergulho tira 1
	boss._hurt_until = -1
	boss.position = A(370, 100)
	boss.corpo.vel = Vector2(0, 4)
	boss.ciclo.force_state("mergulho", 999)
	var mergulhos: int = boss.corpo.dives_left
	reset_player(A(370, 87))
	player().corpo.spdv = 6.0
	await frames(4)
	check(boss.hp == 8 and boss.corpo.state == "subida" and boss.corpo.dives_left == mergulhos - 1 and Game.partida.player_lives == Game.partida.max_lives,
		"pisar no mergulho tira 1 (hp %d, %s, mergulhos %d -> %d)" % [boss.hp, boss.corpo.state, mergulhos, boss.corpo.dives_left])
	boss.hp = 10
	Game.partida.boss_hp = 10
	await frames(45)
	boss.position = A(370, 152)
	boss.ciclo.force_state("atordoado", 999)
	reset_player(A(370, 118))
	player().corpo.spdv = 2.0
	await frames(12)
	check(is_instance_valid(boss) and boss.hp == 9 and Game.partida.boss_hp == 9 and Game.partida.player_lives == Game.partida.max_lives,
		"pisao com ele atordoado tira 1")
	check(is_instance_valid(boss) and boss.vida.nivel_dano() == 1, "1o golpe ja aparece no gaviao (linha de dano 1)")
	await frames(45)
	reset_player(A(370, 118))
	player().corpo.spdv = 2.0
	await frames(12)
	check(is_instance_valid(boss) and boss.hp == 8 and boss.corpo.state == "subida", "2o golpe: ele levanta voo")
	# piscando depois do golpe ele nao machuca: subir logo depois do pisao nao fere o pato
	await frames(20)
	check(Game.partida.player_lives == Game.partida.max_lives, "2o golpe: o gaviao subindo nao machuca o pato")
	# caixa arremessada: no atordoado ela so quica (a caixa atordoa, nao tira vida)
	boss.position = A(400, 152)
	boss.ciclo.force_state("atordoado", 999)
	boss._hurt_until = -1
	var hp_antes: int = boss.hp
	var caixa: Caixa = node("Itens/Caixa1")
	caixa.position = A(344, 160)
	caixa.corpo.vel = Vector2.ZERO
	caixa.corpo.state = "idle"
	reset_player(A(328, 160))
	player().corpo.xscale = 1
	await frames(2)
	await press_key(KEY_X)
	await frames(2)
	await press_key(KEY_X)
	for i in 60:
		await frames(1)
		if caixa.corpo.state == "idle":
			break
	check(boss.hp == hp_antes and Game.partida.boss_hp == hp_antes and boss.corpo.state == "atordoado" and caixa.corpo.state == "idle",
		"caixa no Rei atordoado nao tira vida: so quica e cai (hp %d, %s, caixa %s)" % [boss.hp, boss.corpo.state, caixa.corpo.state])
	check(boss.vida.nivel_dano() == 1, "o desenho do dano so muda com o pisao (linha %d)" % boss.vida.nivel_dano())
	await _test_caixa_atordoa(boss, caixa)

	# atordoado aceita 2 golpes mesmo depois de um golpe no ataque anterior
	boss.hp = 8
	Game.partida.boss_hp = 8
	boss.corpo.golpe_no_ataque = true
	boss._hurt_until = -1
	boss.position = A(400, 152)
	boss.ciclo.force_state("atordoado", 999)
	boss.corpo.golpe_no_ataque = true
	check(boss.vida.pode_levar_golpe(), "atordoado ele pode ser pisado mesmo com o golpe do ataque anterior")
	boss.hit(1)
	boss._hurt_until = -1
	check(boss.hp == 7, "o golpe no atordoado conta (hp %d)" % boss.hp)

	print("-- etapa 2")
	boss.hp = 6
	Game.partida.boss_hp = 6
	boss._hurt_until = -1
	boss.position = A(400, 152)
	boss.ciclo.force_state("atordoado", 999)
	reset_player(A(400, 118))
	player().corpo.spdv = 2.0
	await frames(12)
	check(is_instance_valid(boss) and boss.hp == 5 and boss.corpo.state == "transicao" and boss.corpo.stage == 2,
		"com 5 de vida perdida vai para a etapa 2")
	check(get_tree().get_nodes_in_group("item").filter(func(n): return n.scene_file_path == VidaScene.resource_path).size() >= 1,
		"deixa cair um coracao")
	var coracoes := func() -> int:
		return get_tree().get_nodes_in_group("item").filter(
			func(n): return n.scene_file_path == VidaScene.resource_path and not n.is_queued_for_deletion()).size()
	var n_cor: int = coracoes.call()
	boss.vida.start_transition()
	check(coracoes.call() == n_cor, "etapa 2 de novo nao solta um 2o coracao")
	await wait_boss(boss, "voo", 200)
	check(boss.corpo.dives_left == 5 and boss.ritmo.dive_speed() > 4.0, "etapa 2: 5 mergulhos e mais rapido")
	check(boss.vida.nivel_dano() == 3 and boss.voo.altura_pairar() > boss.altura_voo,
		"etapa 2: cores apagadas e voo mais baixo e pesado")

	print("-- derrota")
	for k in 5:
		if not is_instance_valid(boss) or boss.is_queued_for_deletion():
			break
		boss._hurt_until = -1
		boss.position = A(400, 152)
		boss.ciclo.force_state("atordoado", 999)
		reset_player(A(400, 118))
		player().corpo.spdv = 2.0
		await frames(50)
	check(not is_instance_valid(boss) or boss.is_queued_for_deletion(), "10 golpes derrotam o gaviao")
	await frames(5)
	check(Game.sala.camera_limit.has_area() and not saida.aberto(),
		"logo depois da vitoria a camera ainda nao mostra a continuacao")
	for i in 200:
		if arena.ciclo.estado == "liberada":
			break
		await frames(1)
	check(saida.aberto() and not Game.partida.boss_visible and not Game.sala.camera_limit.has_area(),
		"a grade da saida sobe e a camera solta")
	await concluir()
	check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase_final"), "saida conclui a fase final e salva")
	check(Game.layout_menus.atual()[0]["label"] == "VER O FINAL", "fase final leva a cutscene")
	Game.legendas.falas_automaticas = false
	await _test_cutscene()


## Luta final: a caixa arremessada ATORDOA o Rei (ele despenca e fica tonto no chao) e nao tira
## vida; o pisao continua sendo o golpe. Depois de um atordoamento por caixa, so outra caixa o
## derruba quando ele voltar a atacar (sem laco infinito).
func _test_caixa_atordoa(boss: Node2D, caixa: Node2D) -> void:
	print("-- luta final: a caixa atordoa o Rei")
	var hp0: int = boss.hp
	var linha0: int = boss.vida.nivel_dano()
	for st in ["voo", "aviso", "mergulho", "subida", "investida"]:
		boss._hurt_until = -1
		boss.position = A(370, 151) if st == "investida" else A(370, 98)
		boss.corpo.dir = 1
		boss.ciclo.force_state(st, 999)
		boss.corpo.vel = Vector2(1.5, 0) if st == "investida" else (Vector2(0, 2) if st == "mergulho" else Vector2.ZERO)
		var n0: int = boss.corpo.atordoado_por_caixa
		reset_player(A(300, 160))
		caixa.position = boss.position + Vector2(-10, 8)
		caixa.corpo.state = "thrown"
		caixa.corpo.carrier = null
		caixa.acerto.acertado = null  # (como num arremesso novo)
		caixa.corpo.vel = Vector2(3.5, -1)
		var caiu := false
		var seguro := true
		for i in 4:
			await frames(1)
			if boss.corpo.state == "caindo":
				caiu = true
				seguro = seguro and not boss.harmful() and not boss.vida.pode_levar_golpe()
		check(caiu and boss.corpo.atordoado_por_caixa == n0 + 1 and boss.hp == hp0 and Game.partida.boss_hp == hp0
			and boss.vida.nivel_dano() == linha0 and caixa.corpo.vel.x < 0.0,
			"caixa no Rei no '%s': ele despenca atordoado, sem perder vida, e a caixa quica (%s)" % [st, boss.corpo.state])
		check(seguro, "caindo ele nao machuca nem pode ser pisado ('%s')" % st)
		var pousou: bool = await wait_boss(boss, "atordoado", 90)
		await frames(1)
		check(pousou and boss.position.y <= 152.0 + OY and boss.stompable,
			"e pousa tonto (no chao ou num meio-bloco), pronto para o pisao (y=%.0f)" % boss.position.y)
	# laco: logo depois de um atordoamento por caixa, outra caixa so quica ate ele voltar a atacar
	boss.corpo.state = "subida"
	check(boss.acerto_de_caixa(caixa) == "quicou" and boss.corpo.state == "subida", "logo depois, outra caixa so quica (subida)")
	boss.corpo.state = "voo"
	check(boss.acerto_de_caixa(caixa) == "quicou" and not boss.queda_caixa.caixa_atordoa(), "e no voo de volta tambem")
	boss.corpo.timer = 0
	await frames(1)
	check(boss.corpo.state == "aviso" and boss.queda_caixa.caixa_atordoa(), "quando ele volta a atacar a caixa volta a atordoar")
	for st in ["fala", "transicao"]:
		boss.ciclo.force_state(st, 999)
		check(boss.acerto_de_caixa(caixa) == "", "nas falas e na troca de etapa a caixa atravessa ('%s')" % st)
	# o pisao continua sendo o golpe: 2 pisoes no atordoado pela caixa e ele levanta voo
	boss._hurt_until = -1
	boss.position = A(370, 98)
	boss.ciclo.force_state("voo", 999)
	caixa.position = boss.position + Vector2(-10, 8)
	caixa.corpo.state = "thrown"
	caixa.acerto.acertado = null
	caixa.corpo.vel = Vector2(3.5, -1)
	await wait_boss(boss, "atordoado", 90)
	reset_player(Vector2(boss.position.x, boss.position.y - 34.0))
	player().corpo.spdv = 2.0
	await frames(12)
	check(boss.hp == hp0 - 1 and Game.partida.boss_hp == hp0 - 1, "pisao no Rei atordoado pela caixa tira 1 (hp %d)" % boss.hp)
	await frames(45)
	reset_player(Vector2(boss.position.x, boss.position.y - 34.0))
	player().corpo.spdv = 2.0
	await frames(12)
	check(boss.hp == hp0 - 2 and boss.corpo.state == "subida", "2o pisao: ele levanta voo (hp %d, %s)" % [boss.hp, boss.corpo.state])
	boss.reiniciar_luta()
	check(boss.corpo.caixa_pronta, "reiniciar a luta libera a caixa de novo")
	boss.hp = hp0
	Game.partida.boss_hp = hp0
	boss.corpo.stage = 1
	await frames(20)
	caixa.position = A(270, 160)
	caixa.corpo.vel = Vector2.ZERO
	caixa.corpo.state = "idle"


func _test_cutscene() -> void:
	print("-- cutscene final")
	Game.acoes_menu.executar("VER O FINAL")
	await wait_room("cutscene_final")
	await frames(5)
	var scene: Node2D = get_tree().current_scene
	check(Game.estado.game_state == "cutscene" and not get_tree().paused and not Game.estado.in_level,
		"cutscene rodando (sem HUD nem pausa)")
	var x0: float = scene.pato.x()
	await frames(30)
	check(scene.relogio.t > 0.3 and scene.pato.x() > x0, "o pato entra andando")
	scene.relogio.t = 8.0
	await frames(2)
	check(scene.pata.x() == RoteiroFinal.PATA_STOP_X and scene.pato.x() == RoteiroFinal.DUCK_STOP_X,
		"o pato e a Pata se encontram")
	var fl := Game.progresso.flores_colhidas()
	check(scene.buque.nivel == Pontuacao.buque_nivel(fl.x, fl.y), "buque pelas flores colhidas (%d de %d -> %d)" % [fl.x, fl.y, scene.buque.nivel])
	check(Pontuacao.buque_nivel(0, 40) == 0 and Pontuacao.buque_nivel(5, 40) == 1 and Pontuacao.buque_nivel(20, 40) == 2
		and Pontuacao.buque_nivel(39, 40) == 2 and Pontuacao.buque_nivel(40, 40) == 3,
		"nenhuma flor, uma flor, buque pequeno (metade) e buque grande (todas)")
	check(scene.ceu.sunset() > 0.2 and scene.ceu.sunset() < 1.0, "o sol esta se pondo")
	scene.relogio.t = RoteiroFinal.DURATION - 0.05
	await wait_room("menu")
	await frames(3)
	check(Game.estado.game_state == "credits" and Game.estado.credits_after_ending, "no fim vao os creditos com FIM")
	check(Game.progresso.zerado, "ver a cutscene final conta como zerar o jogo (libera FASES)")
	await press_key(KEY_ESCAPE)
	check(Game.estado.game_state == "main" and not Game.estado.credits_after_ending, "ESC volta ao menu principal")
	# pular com ENTER
	Game.play_ending()
	await wait_room("cutscene_final")
	await frames(45)
	await press_key(KEY_ENTER)
	await wait_room("menu")
	await frames(3)
	check(Game.estado.game_state == "credits", "ENTER pula a cutscene")
	Game.estado.game_state = "main"
	Game.estado.credits_after_ending = false


# -------------------------------------------------- Fase 4: laboratorio
func _test_mechanics() -> void:
	print("-- laboratorio de mecanicas (Fase 4)")
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await wait_level()
	check(Game.estado.current_level_name == "laboratorio" and Game.partida.total_collectibles == 3, "laboratorio carregado")
	var caixa1: Caixa = node("Itens/Caixa1")
	var caixa2: Caixa = node("Itens/Caixa2")
	var placa: Node2D = node("Mecanicas/Placa1")
	var porta: Node2D = node("Mecanicas/Porta1")
	var fox: Node2D = node("Entidades/Raposa1")
	await frames(10)
	check(caixa1.position.y == 336.0, "caixa parada no chao")
	check(not porta.is_open, "porta comeca fechada")

	print("-- empurrar caixa ate a placa abre a porta")
	reset_player(Vector2(80, 336))
	player().corpo.xscale = 1
	var x0 := caixa1.position.x
	var pushed := false
	var ev := InputEventKey.new()
	ev.physical_keycode = KEY_RIGHT
	ev.pressed = true
	Input.parse_input_event(ev)
	for i in 200:
		await frames(1)
		if caixa1.position.x >= 184.0:
			pushed = true
			break
	var up := InputEventKey.new()
	up.physical_keycode = KEY_RIGHT
	up.pressed = false
	Input.parse_input_event(up)
	await frames(3)
	check(pushed and caixa1.position.x > x0, "pato empurra a caixa (x %.0f -> %.0f)" % [x0, caixa1.position.x])
	check(placa.pressed, "caixa em cima pressiona a placa")
	check(porta.is_open, "placa abre a porta")
	caixa1.position = Vector2(120, 336)
	reset_player(Vector2(40, 336))
	await frames(3)
	check(not placa.pressed and not porta.is_open, "sem peso a porta fecha")
	reset_player(Vector2(184, 336))
	await frames(3)
	check(placa.pressed and porta.is_open, "o pato em cima tambem pressiona")

	print("-- porta fechada bloqueia")
	reset_player(Vector2(220, 336))
	await frames(3)  # sai da placa: porta fecha
	await hold(KEY_RIGHT, 40)
	check(player().position.x <= 232.0, "nao atravessa a porta fechada (x=%.0f)" % player().position.x)

	print("-- pegar e arremessar (D1/D2)")
	caixa2.position = Vector2(272, 336)
	reset_player(Vector2(256, 336))  # mascara termina em 264 = borda da caixa
	player().corpo.xscale = 1
	porta.set_active(true)
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == caixa2 and caixa2.corpo.state == "carried", "X pega a caixa da frente")
	check(not caixa2.is_in_group("solid"), "caixa carregada nao e solida")
	await frames(2)
	check(caixa2.position.y < player().position.y - 10.0, "caixa acima da cabeca")
	fox.position = Vector2(330, 336)
	fox.start_x = 330.0
	fox.dir = -1
	check(fox.derrota_inicio() >= 0, "raposa do laboratorio tem a animacao de derrota")
	await press_key(KEY_X)
	check(player().corpo.carrying == null and caixa2.corpo.state == "thrown", "X de novo arremessa")
	for i in 60:
		await frames(1)
		if caixa2.corpo.state == "idle":
			break
	check(not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado, "caixa arremessada derrota a raposa")
	check(caixa2.corpo.state == "idle" and caixa2.is_in_group("solid"), "caixa pousa e volta a ser solida")

	print("-- pousar com BAIXO + X e sem espaco acima")
	reset_player(Vector2(caixa2.position.x - 16.0, 336))
	player().corpo.xscale = 1
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == caixa2, "pega de novo")
	var down := InputEventKey.new()
	down.physical_keycode = KEY_DOWN
	down.pressed = true
	Input.parse_input_event(down)
	await press_key(KEY_X)
	var down_up := InputEventKey.new()
	down_up.physical_keycode = KEY_DOWN
	down_up.pressed = false
	Input.parse_input_event(down_up)
	await frames(5)
	check(player().corpo.carrying == null and caixa2.corpo.state == "idle", "BAIXO + X pousa a caixa")
	check(absf(caixa2.position.x - (player().position.x + 16.0)) < 1.0 and caixa2.position.y == 336.0,
		"pousada logo a frente, no chao")
	var teto := BlockScene.instantiate()
	teto.position = Vector2(caixa2.position.x - 40.0, 336.0 - 18.0)  # bloco 2 px acima da cabeca
	teto.tiles_w = 3
	get_tree().current_scene.add_child(teto)
	reset_player(Vector2(caixa2.position.x - 16.0, 336))
	await frames(2)
	await press_key(KEY_X)
	check(player().corpo.carrying == null, "sem espaco acima da cabeca nao pega")
	teto.queue_free()
	await frames(4)
	# (o X recusado nao fica guardado: tirar o teto nao faz o pato pegar a caixa depois)
	check(player().corpo.carrying == null and caixa2.corpo.state == "idle", "sem espaco acima nao pega: a caixa fica no chao")

	print("-- cipo")
	reset_player(Vector2(448, 336))
	await hold(KEY_UP, 130)
	check(player().corpo.climbing, "CIMA no cipo escala")
	check(player().position.y == 288.0, "para no topo do cipo (y=%.1f)" % player().position.y)
	await hold(KEY_RIGHT, 25)
	await frames(20)
	check(not player().corpo.climbing and player().position.y == 288.0 and player().position.x > 460.0,
		"sai andando para a plataforma de cima (%s)" % [player().position])
	reset_player(Vector2(448, 288))  # em pe no topo do cipo
	player().corpo.climbing = false
	await frames(2)
	await hold(KEY_DOWN, 20)
	check(player().position.y > 300.0, "BAIXO no topo desce o cipo (y=%.1f)" % player().position.y)
	reset_player(Vector2(448, 320))
	player().corpo.climbing = true
	await frames(1)
	await press_key(KEY_SPACE)
	await frames(2)
	check(not player().corpo.climbing and player().corpo.spdv < 0.0, "PULO solta do cipo")

	print("-- plataforma movel")
	var plat: Node2D = node("Mecanicas/PlataformaMovel")
	for i in 400:  # espera a plataforma voltar ao inicio
		await frames(1)
		if plat._t == 0.0 and plat._wait > 0:
			break
	reset_player(Vector2(plat.position.x + 24.0, 288))
	var px0 := player().position.x
	var plat_x0 := plat.position.x
	await frames(plat._wait + 80)
	var moved := plat.position.x - plat_x0
	check(moved > 20.0, "plataforma anda (%.1f px)" % moved)
	check(absf((player().position.x - px0) - moved) < 1.5 and player().position.y == 288.0,
		"leva o pato junto (pato %.1f, plataforma %.1f)" % [player().position.x - px0, moved])

	print("-- agua do laboratorio leva ao checkpoint")
	reset_player(Vector2(504, 288))
	await frames(2)
	check(Game.partida.has_checkpoint, "checkpoint do laboratorio ativo")
	reset_player(Vector2(620, 336))
	await frames(3)
	check(Game.partida.player_lives == Game.partida.max_lives - 1 and player().position.distance_to(Vector2(504, 288)) < 4.0,
		"cair na agua custa 1 vida e volta ao checkpoint")

	print("-- laboratorio nao salva progresso")
	var best_before: Dictionary = Game.progresso.best.duplicate(true)
	await concluir()
	check(Game.estado.game_state == "complete", "saida do laboratorio conclui")
	check(Game.progresso.best == best_before and not Game.progresso.best.has("laboratorio"), "nenhum recorde gravado")


## Chefe de mentira para a arena (so o contrato que arena_chefe.gd usa).
func _chefe_falso() -> Node2D:
	var gs := GDScript.new()
	gs.source_code = "extends Node2D\nsignal defeated\nvar hp := 3\nvar comecou := 0\nvar reiniciou := 0\n" \
		+ "func comecar_luta(_arena) -> void:\n\tcomecou += 1\n" \
		+ "func reiniciar_luta() -> void:\n\treiniciou += 1\n"
	gs.reload()
	var n := Node2D.new()
	n.set_script(gs)
	n.name = "ChefeFalso"
	return n


func _test_arena() -> void:
	print("-- arena de chefe (arena_chefe.gd): fecha, prende a camera, reinicia e libera")
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await wait_level()
	var fox := get_tree().current_scene.get_node_or_null("Entidades/Raposa1")
	if fox != null:
		fox.queue_free()
	var chefe := _chefe_falso()
	get_tree().current_scene.add_child(chefe)
	var arena: ArenaChefe = preload("res://scenes/arena_chefe.tscn").instantiate()
	arena.retangulo = Rect2(16, 144, 384, 216)
	arena.tipo_portao = "torre"
	arena.portoes_entrada = PackedVector2Array([Vector2(16, 336)])
	arena.portoes_saida = PackedVector2Array([Vector2(384, 336)])
	arena.chefe = chefe.get_path()
	arena.espera_saida = 10
	reset_player(Vector2(600, 288))  # fora da arena
	get_tree().current_scene.add_child(arena)
	await frames(3)
	var entrada: PortaoArena = arena.portoes.entrada[0]
	var saida: PortaoArena = arena.portoes.saida[0]
	check(arena.ciclo.estado == "aberta" and not entrada.is_in_group("solid") and not Game.sala.camera_limit.has_area(),
		"arena comeca aberta, portoes nao solidos e camera livre")

	reset_player(Vector2(70, 336))
	await frames(2)
	check(arena.ciclo.estado == "fechando" and Game.sala.camera_limit == arena.retangulo and Game.sala.arena_chefe == arena,
		"pato inteiro dentro: a arena fecha e prende a camera (%s)" % arena.ciclo.estado)
	check(entrada.is_in_group("solid") and Solids.hits(Solids.snapshot(get_tree()), Rect2(20, 300, 4, 4)),
		"portao fechando ja e solido")
	check(entrada.get_rect() == Rect2(16, 288, 16, 47),
		"caixa do portao da torre = desenho (sem a linha vazia de baixo): %s" % [entrada.get_rect()])
	var pf := PortaoArena.new("fazenda", Vector2(0, 100))
	check(pf.get_rect() == Rect2(0, 56, 16, 44),
		"caixa do portao da fazenda sem os juncos do topo: %s" % [pf.get_rect()])
	pf.free()
	# fechamento natural: a camera desliza (pixels inteiros) e o que aparece de fora so diminui
	var fora_antes := INF
	var so_diminui := true
	var passo_max := 0.0
	var cam_antes := Game.sala.cam_pos
	for i in 32:
		await frames(1)
		var c := Game.sala.cam_pos
		var fora := maxf(0.0, 16.0 - c.x) + maxf(0.0, c.x + 384.0 - 400.0)
		fora += maxf(0.0, 144.0 - c.y) + maxf(0.0, c.y + 216.0 - 360.0)
		so_diminui = so_diminui and fora <= fora_antes and c == c.floor()
		passo_max = maxf(passo_max, (c - cam_antes).length())
		fora_antes = fora
		cam_antes = c
	check(so_diminui and passo_max < 24.0,
		"camera desliza ao fechar sem mostrar mais do que mostrava (maior passo %.0f px)" % passo_max)
	check(Game.sala.cam_pos == Vector2(16, 144), "fim do deslize: camera presa ao retangulo (%s)" % [Game.sala.cam_pos])
	await frames(8)
	check(arena.ciclo.estado == "luta" and entrada.fechado() and saida.fechado() and chefe.comecou == 1,
		"portoes fechados (16 quadros) e o chefe avisado")
	await hold(KEY_LEFT, 60)
	check(player().position.x >= 40.0, "o portao da entrada segura o pato (x=%.0f)" % player().position.x)
	var preso := true
	for i in 30:
		await frames(1)
		preso = preso and Game.sala.cam_pos.x >= 16.0 and Game.sala.cam_pos.x + 384.0 <= 400.0 and Game.sala.cam_pos.y >= 144.0
	check(preso, "a camera nunca mostra nada fora da arena")

	print("-- arena: pato reaparece fora (checkpoint) -> tudo volta ao estado de antes")
	reset_player(Vector2(504, 288))
	await frames(2)
	check(arena.ciclo.estado == "aberta" and entrada.aberto() and saida.aberto() and not entrada.is_in_group("solid"),
		"portoes abertos na hora")
	check(not Game.sala.camera_limit.has_area() and chefe.reiniciou == 1, "camera solta e chefe.reiniciar_luta()")

	print("-- arena: chefe derrotado -> saida abre e a camera volta suave")
	reset_player(Vector2(70, 336))
	await frames(45)
	check(arena.ciclo.estado == "luta" and chefe.comecou == 2, "fecha de novo ao voltar")
	reset_player(Vector2(360, 336))
	await frames(5)
	chefe.hp = 0
	await frames(2)
	check(arena.ciclo.estado == "vencida", "chefe com hp 0: arena vencida")
	var xs: Array = []
	for i in 120:
		await frames(1)
		if arena.ciclo.estado == "liberada" or xs.size() > 0:
			xs.append(Game.sala.cam_pos.x)
		if xs.size() > 60:
			break
	check(saida.aberto() and not saida.is_in_group("solid") and entrada.fechado(),
		"a saida abre (animacao reversa) e a entrada continua fechada")
	check(not Game.sala.camera_limit.has_area() and Game.sala.arena_chefe == null, "camera solta")
	var salto := 0.0
	var inteiro := true
	for i in range(1, xs.size()):
		salto = maxf(salto, absf(xs[i] - xs[i - 1]))
		inteiro = inteiro and xs[i] == floorf(xs[i])
	check(xs.size() > 40 and salto <= 8.0 and inteiro and xs[-1] == 170.0,
		"transicao suave em pixels inteiros (maior passo %.0f px, fim x=%s)" % [salto, xs[-1] if xs.size() > 0 else -1])

	print("-- arena: depois da vitoria o pato reaparece do lado de fora da entrada -> ela abre")
	reset_player(Vector2(4, 336))  # checkpoint antes da arena (respawn)
	await frames(2)
	check(entrada.aberto() and not entrada.is_in_group("solid"), "a entrada abre na hora: o pato nao fica preso")
	arena.queue_free()
	chefe.queue_free()
	await frames(1)

	print("-- arena estreita (352 px): respawn colado/acima da arena e morte depois da vitoria")
	var chefe2 := _chefe_falso()
	get_tree().current_scene.add_child(chefe2)
	var arena2: ArenaChefe = preload("res://scenes/arena_chefe.tscn").instantiate()
	arena2.retangulo = Rect2(32, 144, 352, 216)
	arena2.tipo_portao = "torre"
	arena2.portoes_entrada = PackedVector2Array([Vector2(368, 336)])
	arena2.portoes_saida = PackedVector2Array([Vector2(32, 336)])
	arena2.chefe = chefe2.get_path()
	arena2.espera_saida = 60
	reset_player(Vector2(200, 336))
	get_tree().current_scene.add_child(arena2)
	await frames(45)
	check(arena2.ciclo.estado == "luta" and Game.sala.cam_pos.x == 16.0,
		"arena estreita fecha com a camera centrada (x=%s)" % Game.sala.cam_pos.x)
	check(arena2.cortina.visible, "a sobra da tela vira parede (cortina) com a arena estreita fechada")
	reset_player(Vector2(200, 120))  # checkpoint logo acima da arena: teleporte para fora
	await frames(2)
	check(arena2.ciclo.estado == "aberta" and chefe2.reiniciou == 1 and not arena2.cortina.visible,
		"respawn colado na arena (acima dela) reinicia a luta (%s)" % arena2.ciclo.estado)
	reset_player(Vector2(200, 336))
	await frames(45)
	check(arena2.ciclo.estado == "luta", "fecha de novo")
	chefe2.hp = 0
	await frames(2)
	check(arena2.ciclo.estado == "vencida", "vencida")
	reset_player(Vector2(504, 288))  # morreu e reapareceu fora antes da saida abrir
	await frames(2)
	var tudo_aberto := true
	for g: Node2D in arena2.portoes.entrada + arena2.portoes.saida:
		tudo_aberto = tudo_aberto and g.aberto() and not g.is_in_group("solid")
	check(arena2.ciclo.estado == "liberada" and tudo_aberto and not Game.sala.camera_limit.has_area(),
		"morte depois da vitoria: entrada e saida abrem e a camera solta (%s)" % arena2.ciclo.estado)
	arena2.queue_free()
	chefe2.queue_free()
	await frames(1)


func _toque(idx: int, pos: Vector2, pressed: bool) -> void:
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


func _test_toque() -> void:
	print("-- controles de toque (toque.gd)")
	var tq: ControlesToque = Game.toque
	check(tq != null, "Game cria os controles de toque")
	tq.forcar = true
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await wait_level()
	reset_player(Vector2(600, 288))
	_toque(0, Vector2(10, 10), true)  # um toque qualquer liga o modo toque
	_toque(0, Vector2(10, 10), false)
	await frames(2)
	check(tq.ativo() and tq.visible, "jogando com toque: controles aparecem")

	_toque(1, LayoutToque.PULO_C, true)
	check(Input.is_action_pressed("jump"), "botao A aperta pular")
	_toque(1, LayoutToque.PULO_C, false)
	check(not Input.is_action_pressed("jump"), "soltar o dedo solta pular")

	_toque(2, LayoutToque.PEGA_C, true)
	check(Input.is_action_pressed("grab") and not Input.is_action_pressed("jump"), "botao B aperta pegar")
	_toque(2, LayoutToque.PEGA_C, false)

	_toque(3, LayoutToque.DPAD_C + Vector2(-12, 0), true)
	check(Input.is_action_pressed("left") and not Input.is_action_pressed("right"), "direcional: esquerda")
	var x0 := player().position.x
	await frames(10)
	check(player().position.x < x0, "segurando esquerda o pato anda para a esquerda")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(12, 0))
	check(Input.is_action_pressed("right") and not Input.is_action_pressed("left"),
		"arrastar o dedo para a direita troca a direcao")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(10, -10))
	check(Input.is_action_pressed("right") and Input.is_action_pressed("up"), "diagonal direita+cima")
	_arrasta(3, LayoutToque.DPAD_C + Vector2(60, 0))
	check(Input.is_action_pressed("right"), "dedo que escorrega para fora continua no direcional")
	# dois dedos ao mesmo tempo: andar e pular
	_toque(4, LayoutToque.PULO_C + Vector2(3, 2), true)
	check(Input.is_action_pressed("right") and Input.is_action_pressed("jump"), "dois dedos: andar e pular juntos")
	_toque(4, LayoutToque.PULO_C, false)
	_toque(3, LayoutToque.DPAD_C, false)
	check(not Input.is_action_pressed("right") and not Input.is_action_pressed("up"), "soltar o direcional solta tudo")

	_toque(5, Vector2(192, 120), true)
	check(not Input.is_action_pressed("jump") and tq.dedos.vazio(), "toque no meio da tela nao aperta nada")
	_toque(5, Vector2(192, 120), false)

	_toque(6, LayoutToque.PAUSA.get_center(), true)
	await frames(2)
	check(Game.estado.game_state == "pause", "botao de pausa pausa o jogo")
	check(not tq.visible and not Input.is_action_pressed("pause"), "na pausa os controles somem e nada fica apertado")
	_toque(6, LayoutToque.PAUSA.get_center(), false)
	Game.estado.ui_selection = 0
	await press_key(KEY_ENTER)
	for i in 4:  # a tecla chega no quadro de PROCESSO (com a maquina ocupada, depois da fisica)
		await get_tree().process_frame
	await frames(2)
	check(Game.estado.game_state == "playing" and not tq.usando_toque and not tq.visible,
		"apertar tecla esconde os controles de toque")
	_toque(0, Vector2(10, 10), true)
	_toque(0, Vector2(10, 10), false)
	await frames(2)
	check(tq.visible, "novo toque mostra os controles de novo")

	check(InputMap.action_get_events("jump").any(func(e): return e is InputEventJoypadButton),
		"controle (gamepad): pular mapeado")
	check(InputMap.action_get_events("left").any(func(e): return e is InputEventJoypadMotion),
		"controle: analogico mapeado")
	tq.forcar = false
	tq.usando_toque = false
	tq.soltar_tudo()


func _test_olhar() -> void:
	print("-- olhar para cima e para baixo")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await wait_level()
	for e in get_tree().get_nodes_in_group("enemy"):
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)
	reset_player(Vector2(200, 304))
	await frames(40)
	var p := player()
	var y0 := Game.sala.cam_pos.y
	var pos0 := p.position
	Input.action_press("up")
	await frames(6)
	check(p.arte.sprite.animation == "look_up" and Game.sala.camera_olhar == 0.0, "segurar CIMA parado: o pato olha para cima")
	await frames(60)
	check(Game.sala.camera_olhar < 0.0 and Game.sala.cam_pos.y < y0 - 20.0,
		"segurando um pouco, a camera sobe (%.0f -> %.0f)" % [y0, Game.sala.cam_pos.y])
	check(p.position == pos0, "olhar nao mexe o pato (%s -> %s)" % [pos0, p.position])
	Input.action_release("up")
	await frames(60)
	check(Game.sala.camera_olhar == 0.0 and absf(Game.sala.cam_pos.y - y0) < 2.0, "soltar: a camera volta")
	Input.action_press("down")
	await frames(70)
	# no fundo da sala a camera ja esta no limite de baixo: ela desce so ate onde a sala deixa
	var limite_baixo := float(Game.sala.room_height) - Game.sala.view_size.y
	check(p.arte.sprite.animation == "look_down" and Game.sala.camera_olhar > 0.0
		and (Game.sala.cam_pos.y > y0 or absf(Game.sala.cam_pos.y - limite_baixo) <= 1.0) and p.position == pos0,
		"segurar BAIXO: olha para baixo e a camera desce (%s, %.0f, %.0f -> %.0f, %s)"
		% [p.arte.sprite.animation, Game.sala.camera_olhar, y0, Game.sala.cam_pos.y, p.position])
	Input.action_press("right")
	await frames(3)
	check(Game.sala.camera_olhar == 0.0 and p.arte.sprite.animation != "look_down", "andando nao olha")
	Input.action_release("right")
	Input.action_release("down")
	await frames(30)
	check(p.arte.sprite.sprite_frames.get_frame_count("look_up") == 16
		and p.arte.sprite.sprite_frames.get_frame_count("look_down") == 16, "olhar: 16 quadros cada")


func _test_teclas() -> void:
	print("-- trocar teclas (CONTROLES)")
	var tem := func(acao: String, k: int) -> bool:
		return InputMap.action_get_events(acao).any(func(e): return e is InputEventKey and e.physical_keycode == k)
	Game.mapa_teclas.teclas_padrao()
	check(tem.call("jump", KEY_SPACE) and tem.call("pause", KEY_ESCAPE) and tem.call("confirm", KEY_ENTER),
		"teclas padrao no InputMap")
	Game.config.definir_tecla("jump", 0, KEY_Z)
	check(tem.call("jump", KEY_Z) and not tem.call("jump", KEY_SPACE) and tem.call("confirm", KEY_Z),
		"PULAR trocado para Z (e Z confirma nos menus)")
	Game.config.definir_tecla("jump", 0, KEY_X)
	check(Game.mapa_teclas.teclas["jump"][0] == KEY_X and Game.mapa_teclas.teclas["grab"][0] == KEY_Z and tem.call("grab", KEY_Z)
		and not tem.call("grab", KEY_X), "tecla de outra acao: as duas trocam de lugar")
	var cfg := ConfigFile.new()
	cfg.load(Game.config.settings_path)
	check(cfg.get_value("teclas", "jump", []) == [KEY_X, KEY_K], "teclas salvas nas configuracoes")
	Game.mapa_teclas.teclas_padrao()
	Game.config.carregar(OS.has_feature("editor"))
	check(Game.mapa_teclas.teclas["jump"][0] == KEY_X, "teclas voltam ao abrir o jogo")

	Game.go_to_menu()
	await wait_room("menu")
	Game.estado.game_state = "controls"
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	check(labels.size() == 9 and labels[4] == "PULAR" and labels[-2] == "PADRÃO" and labels[-1] == "VOLTAR",
		"CONTROLES: 7 acoes, PADRÃO e VOLTAR (%s)" % [labels])
	Game.estado.ui_selection = 4
	Game.espera_tecla.tecla_coluna = 0
	await press_key(KEY_RIGHT)
	await frames(2)
	check(Game.espera_tecla.tecla_coluna == 1, "direita escolhe a segunda coluna")
	await press_key(KEY_ENTER)
	await frames(2)
	check(Game.espera_tecla.tecla_esperando == "jump", "ENTER: espera a tecla nova")
	await press_key(KEY_L)
	await frames(4)
	check(Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"][1] == KEY_L and tem.call("jump", KEY_L),
		"apertar L: PULAR ganha L na segunda coluna")
	check(Game.estado.game_state == "controls" and Game.estado.ui_selection == 4, "a tecla nova nao mexe no menu")
	await press_key(KEY_ENTER)
	await frames(2)
	await press_key(KEY_ESCAPE)
	await frames(4)
	check(Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"][1] == KEY_L and Game.estado.game_state == "controls",
		"ESC cancela a troca sem sair da tela")
	# botao do controle (B nao faz nada nos menus) durante a espera: cancela, como o ESC
	await press_key(KEY_ENTER)
	await frames(2)
	var esperava := Game.espera_tecla.tecla_esperando == "jump"
	var pular_antes: Array = Game.mapa_teclas.teclas["jump"].duplicate()
	var jb := InputEventJoypadButton.new()
	jb.button_index = JOY_BUTTON_B
	jb.pressed = true
	Input.parse_input_event(jb)
	await get_tree().process_frame
	await frames(1)
	var jb_solta := InputEventJoypadButton.new()
	jb_solta.button_index = JOY_BUTTON_B
	jb_solta.pressed = false
	Input.parse_input_event(jb_solta)
	await get_tree().process_frame
	await frames(4)
	check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"] == pular_antes
		and Game.estado.game_state == "controls" and Game.estado.ui_selection == 4,
		"botao do controle cancela a troca sem trocar a tecla nem sair da tela")
	# a acao "pause" apertada direto (botao de pausa do toque) tambem cancela, sem voltar as opcoes
	await press_key(KEY_ENTER)
	await frames(2)
	esperava = Game.espera_tecla.tecla_esperando == "jump"
	pular_antes = Game.mapa_teclas.teclas["jump"].duplicate()
	await get_tree().process_frame  # (apertada no quadro de processo: o menu ve o just_pressed)
	Input.action_press("pause")
	await get_tree().process_frame
	await frames(2)
	Input.action_release("pause")
	await get_tree().process_frame
	await frames(4)
	check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"] == pular_antes
		and Game.estado.game_state == "controls" and Game.estado.ui_selection == 4,
		"PAUSA cancela a troca sem trocar a tecla nem sair da tela")
	# ENTER confirma nos menus: nao pode virar tecla de acao (cancela a espera)
	await press_key(KEY_ENTER)
	await frames(2)
	esperava = Game.espera_tecla.tecla_esperando == "jump"
	pular_antes = Game.mapa_teclas.teclas["jump"].duplicate()
	await press_key(KEY_ENTER)
	await frames(4)
	check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and not tem.call("jump", KEY_ENTER)
		and Game.mapa_teclas.teclas["jump"] == pular_antes and Game.estado.game_state == "controls" and Game.estado.ui_selection == 4,
		"ENTER nao vira tecla de PULAR (cancela a troca)")
	Game.estado.ui_selection = 7
	await press_key(KEY_ENTER)
	await frames(2)
	check(Game.mapa_teclas.teclas["jump"] == [KEY_SPACE, KEY_K] and tem.call("jump", KEY_SPACE), "PADRÃO volta as teclas de fabrica")
	await press_key(KEY_ESCAPE)
	await frames(2)
	check(Game.estado.game_state == "settings", "ESC em CONTROLES volta as opcoes")
	check(MapaTeclas.nome_tecla(KEY_SPACE) == "ESPAÇO" and MapaTeclas.nome_tecla(KEY_A) == "A" and MapaTeclas.nome_tecla(KEY_LEFT) == "SETA <",
		"nomes das teclas na tela")
	# os testes seguintes usam as teclas de fabrica, mesmo se algum check acima falhou no meio
	Game.mapa_teclas.teclas_padrao()
	Game.estado.game_state = "main"


func _test_flores_no_chao() -> void:
	print("-- flores sempre no chao (nenhuma flutuando)")
	var Solids = load("res://scripts/nucleo/solids.gd")
	var no_ar := []
	var reais: Array = Game.fases.lista
	for lv in ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase7", "fase8",
			"fase_final", ListaFases.LABORATORIO]:
		Game.estado.game_state = "playing"
		Game.room_goto(lv)
		await wait_level()
		check(Game.estado.current_level_name == lv, "flores: %s carregada" % lv)
		var snap = Solids.snapshot(get_tree())
		for fl in get_tree().get_nodes_in_group("flor"):
			var p: Vector2 = fl.position
			# (hits_pe: conta tambem os degraus e patamares finos, de mao unica)
			if not Solids.hits_pe(snap, Rect2(p.x - 2.0, p.y, 4.0, 1.0), p.y):
				no_ar.append("%s/%s" % [lv, fl.name])
			if fl.sprite.position.y != 0.0:
				no_ar.append("%s/%s balanca" % [lv, fl.name])
	check(no_ar.is_empty(), "todas as flores plantadas no chao %s" % [no_ar])


## Inimigos com a arte nova: derrotados, saem do grupo "enemy" e continuam na tela tocando os
## 16 quadros de derrota (so somem no fim). Roda na sala que estiver aberta (uma fase).
func _test_derrota_inimigos() -> void:
	print("-- derrota dos inimigos (16 quadros pintados antes de sumir)")
	for nome: String in ["raposa", "jacare", "gaviaozinho", "aguia"]:
		var e: Node2D = load("res://scenes/%s.tscn" % nome).instantiate()
		e.position = Vector2(300, 200)
		get_tree().current_scene.add_child(e)
		check(e.derrota_inicio() >= 0, "%s: a tira tem o bloco de derrota" % nome)
		e.defeat()  # (no mesmo quadro do add_child: a fisica do inimigo nem chega a rodar)
		check(e.derrotado and not e.is_in_group("enemy"), "%s derrotado sai do grupo enemy" % nome)
		await frames(1)
		check(is_instance_valid(e) and not e.is_queued_for_deletion(),
			"%s continua na tela no quadro seguinte (tocando a derrota)" % nome)
		if is_instance_valid(e):
			e.queue_free()
	await frames(1)


func _test_fazenda() -> void:
	print("-- fazenda: animais que conversam, plantacoes e porteira")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await wait_level()
	for e in get_tree().get_nodes_in_group("enemy"):
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)
	var bichos := get_tree().get_nodes_in_group("falante")
	check(bichos.size() == 6 and bichos.all(func(b): return b.falas.size() >= 2),
		"tutorial com 6 animais, cada um com falas (%d)" % bichos.size())
	var plantas := get_tree().get_nodes_in_group("sombra_cenario").size()
	check(node("Decoracao/Repolho1") != null and node("Decoracao/Espantalho1") != null, "plantacoes e espantalho na fazenda")
	var vaca: Node2D = node("Animais/Vaca")
	reset_player(vaca.position + Vector2(-20, 0))
	await frames(5)
	# perto e calculado no _process do bicho: com o jogo pesado, os 5 quadros de fisica podem
	# cair dentro de um quadro de processo so; espera 2 quadros de processo tambem
	await get_tree().process_frame
	await get_tree().process_frame
	check(vaca.perto and vaca.fala_atual == -1 and not vaca.is_showing(), "perto da vaca: ela espera a conversa")
	await press_key(KEY_UP)
	await frames(15)
	check(vaca.fala_atual == 0 and vaca.is_showing() and vaca._lines()[0].begins_with("MUUU"),
		"CIMA conversa: primeira fala no balao")
	check(player().arte.sprite.animation != "look_up", "perto do animal CIMA nao vira olhar")
	await press_key(KEY_UP)
	await frames(5)
	check(vaca.fala_atual == 1, "CIMA de novo: proxima fala")
	reset_player(vaca.position + Vector2(-120, 0))
	await frames(20)
	check(not vaca.perto and vaca.fala_atual == -1 and not vaca.is_showing(), "afastou: a conversa recomeca")

	# frase longa sem '|' quebra dentro do balao (o mesmo corte das placas)
	var falas_antes: Array = vaca.falas
	vaca.falas = ["MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU", "OI"]
	vaca.fala_atual = 0
	var cabem := true
	for l: String in vaca._lines():
		cabem = cabem and TextoCaixa.largura(l) <= vaca.LARGURA_BALAO
	check(vaca._lines().size() >= 2 and vaca._lines()[0].begins_with("MUUU") and cabem,
		"fala longa do bicho quebra em linhas dentro do balao (%d)" % vaca._lines().size())
	vaca.falas = falas_antes
	vaca.fala_atual = -1

	Game.room_goto("fase1")
	await wait_level()
	check(get_tree().current_scene.get_node_or_null("Mecanicas/Porta1") == null, "fase 2: a porteira saiu (porta so na torre)")
	check(get_tree().get_nodes_in_group("falante").size() >= 2, "animais na parte da fazenda da fase 2")


## Entradas na fase 1 pelo menu (sempre com a cutscene) e recomecos (sem ela).
func _test_cutscene_sempre() -> void:
	print("-- fase 1 pelo menu sempre passa pela cutscene; recomecar nao")
	Game.go_to_menu()
	await wait_room("menu")
	Game.progresso.unlocked_count = maxi(Game.progresso.unlocked_count, 2)
	Game.estado.game_state = "levels"
	Game.estado.ui_selection = 0
	await press_key(KEY_ENTER)
	await wait_room("cutscene_inicial")
	check(Game.sala.room == "cutscene_inicial" and Game.estado.game_state == "cutscene", "FASES > fazenda abre a cutscene inicial")
	await frames(10)
	get_tree().current_scene.relogio.t = 1.0  # (so pula depois de 0,5 s de cutscene)
	await press_key(KEY_ENTER)
	await wait_level()
	check(Game.estado.current_level_name == "tutorial", "pulando a cutscene entra na fazenda")
	Game.estado.game_state = "pause"
	Game.acoes_menu.executar("RECOMEÇAR")
	await wait_level()
	check(Game.sala.room == "tutorial" and Game.estado.game_state == "playing", "RECOMEÇAR na fazenda vai direto, sem cutscene")
	Game.estado.game_state = "gameover"
	Game.acoes_menu.executar("TENTAR DE NOVO")
	await wait_level()
	check(Game.sala.room == "tutorial", "TENTAR DE NOVO na fazenda vai direto, sem cutscene")
	Game.go_to_menu()
	await wait_room("menu")
	Game.estado.game_state = "levels"
	Game.estado.ui_selection = 1
	await press_key(KEY_ENTER)
	var passou_na_cutscene := false
	for i in 180:
		await frames(1)
		passou_na_cutscene = passou_na_cutscene or Game.sala.room == "cutscene_inicial"
		if Game.estado.in_level and not Game.estado.transitioning and player() != null:
			break
	check(Game.estado.current_level_name == "fase1" and not passou_na_cutscene, "FASES > outra fase entra direto, sem cutscene")
	Game.go_to_menu()
	await wait_room("menu")


## Save de versao antiga: os recordes das fases refeitas depois dela somem, os outros ficam.
func _test_migracao() -> void:
	print("-- save antigo: recordes das fases refeitas")
	var rec := {"score": 80, "stars": 2, "time": 50.0}
	# versao 5 refez tudo menos o brejo (fase2); a 4 ja tinha refeito o brejo
	for caso in [[4, ["fase2"], ["fase1", "fase4", "fase5", "fase6", "fase7", "fase_final"]],
			[3, [], ["fase1", "fase2", "fase4", "fase5", "fase6", "fase7", "fase_final"]],
			[1, [], ["fase1", "fase2", "fase4", "fase5", "fase_final", "fase6", "fase7"]]]:
		var cfg := ConfigFile.new()
		cfg.set_value("progress", "versao", caso[0])
		cfg.set_value("progress", "unlocked", 9)
		cfg.set_value("progress", "best", {"fase1": rec, "fase2": rec, "fase4": rec, "fase5": rec,
			"fase6": rec, "fase7": rec, "fase_final": rec})
		cfg.save(Game.progresso.save_path)
		Game.progresso.best = {}
		Game.progresso.carregar()
		var ficou: bool = (caso[1] as Array).all(func(id): return Game.progresso.best.has(id))
		var saiu: bool = (caso[2] as Array).all(func(id): return not Game.progresso.best.has(id))
		var lido := ConfigFile.new()
		lido.load(Game.progresso.save_path)
		check(ficou and saiu and int(lido.get_value("progress", "versao", 0)) == ProgressoSalvo.SAVE_VERSAO,
			"save versao %d: ficam %s, saem %s (%s)" % [caso[0], caso[1], caso[2], Game.progresso.best.keys()])
	_delete(TEST_SAVE)
	Game.progresso.best = {}
	Game.progresso.carregar()


## Pecas novas do fim de fase e da torre: tocha de parede, placa, estrada e paisagem que muda.
func _test_fim_de_fase() -> void:
	print("-- arte nova: placa, estrada e tocha")
	var spr = load("res://scripts/nucleo/sprites.gd")
	var seta: Texture2D = spr.art("seta")
	check(seta != null and seta.get_width() == 320 and seta.get_height() == 24, "seta.png: 16 quadros de 20x24")
	if seta != null:
		var img := seta.get_image()
		var formas := {}
		for q in 16:
			var bits := PackedByteArray()
			for y in 24:
				for x in 20:
					bits.append(1 if img.get_pixel(q * 20 + x, y).a > 0.5 else 0)
			formas[bits] = true
		check(formas.size() >= 12, "a placa balanca: %d silhuetas diferentes em 16 quadros" % formas.size())
	check(spr.art("cenario/estrada") != null and spr.art("cenario/estrada").get_size() == Vector2(64, 16),
		"cenario/estrada.png: 4 blocos de 16x16")
	check(spr.art_size("cenario/tocha_parede", 16) == Vector2(8, 16), "tocha de parede: 16 quadros de 8x16")

	print("-- tutorial: estrada no fim, sem tufos nela")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await wait_level()
	await frames(3)  # (call_deferred do ambiente e da limpeza)
	var chao: TileMapLayer = node("ChaoSeguinte")
	var src := chao.tile_set.get_source(0) as TileSetAtlasSource
	var celulas := chao.get_used_cells()
	check(src != null and src.texture == spr.art("cenario/estrada") and celulas.size() > 0
		and celulas.all(func(c): return chao.get_cell_atlas_coords(c).y == 0 and chao.get_cell_atlas_coords(c).x < 4),
		"a camada ChaoSeguinte vira estrada de terra batida (%d blocos)" % celulas.size())
	var cobertos := {}
	for c in celulas:
		cobertos[c] = true
	var tufos := (node("Ambiente") as Ambiente).detalhes.lista.filter(func(d):
		return str(d[1]) in ["tufo", "flor"] and cobertos.has(Vector2i(floori(d[0].x / 16.0), floori((d[0].y + 8.0) / 16.0))))
	check(tufos.is_empty(), "nenhum tufo nem florzinha em cima da estrada (%d)" % tufos.size())

	print("-- fase 3: a pedra da torre entra misturada, bloco a bloco")
	Game.room_goto("fase3")
	await wait_level()
	var grama: TileMapLayer = node("Terreno")
	var pedra: TileMapLayer = node("TerrenoSeguinte")
	var colunas := {}
	for c in pedra.get_used_cells():
		colunas[c.x] = true
	var tem_grama := {}
	for g in grama.get_used_cells():
		tem_grama[g.x] = true
	# coluna so de pedra com grama na seguinte = pilar de pedra solto no meio da grama
	var pilares := colunas.keys().filter(func(x): return not tem_grama.has(x) and tem_grama.has(x + 1))
	var mistas := colunas.keys().filter(func(x): return tem_grama.has(x))
	check(colunas.size() > 0 and pilares.is_empty() and mistas.size() >= 4,
		"pedra e grama misturadas bloco a bloco (%d colunas mistas), sem pilar de pedra solto (%s)" % [mistas.size(), pilares])
	var c0: Vector2i = pedra.get_used_cells()[0]
	check(Solids.hits(Solids.snapshot(get_tree()), Rect2(c0.x * 16 + 4, c0.y * 16 + 4, 8, 8)), "os blocos de pedra misturados sao solidos")

	print("-- fase 4: no fim da arena a paisagem vira a parede da torre")
	var par3: Node = node("Parallax")
	check(par3.tema == 13 and par3.tema_seguinte == 5, "arena do brejo -> base da torre")
	par3.progresso_tema = 1.0
	check(par3.luz_ambiente().is_equal_approx(Color(0.66, 0.62, 0.8)),
		"com a paisagem mudada toda, a luz e a do corredor da torre (%s)" % [par3.luz_ambiente()])
	par3.progresso_tema = 0.0

	print("-- fase 8 (poco alto): luz da placa e paisagem que muda")
	Game.room_goto("fase8")
	await wait_level()
	for i in 200:
		await frames(1)
		if player().corpo.player_state == "alive":
			break
	await frames(5)
	var par: Node = node("Parallax")
	check(par.transicao == 300.0 and par.progresso_tema == 0.0,
		"comeca no proprio tema (progresso %.2f, transicao %.0f)" % [par.progresso_tema, par.transicao])
	var ex: Node2D = node("Itens/Saida")
	reset_player(ex.position + Vector2(-24, 0))
	await frames(40)
	check(par.progresso_tema == 1.0, "parado na placa a paisagem ja mudou toda (%.2f)" % par.progresso_tema)
	# a placa da fase 9 fica escondida atras do portao: quem ilumina a saida e o portao do topo
	var portao_luz: Node2D = node("Mecanicas/PortaoTopo")
	var luz_placa := (node("Luz").coletar() as Array).any(func(l): return l[0] == ex.global_position + Vector2(0, -16))
	check(ex.invisivel and ex.is_in_group("exit") and not ex.is_in_group("luz") and not luz_placa
		and portao_luz.is_in_group("luz") and not (portao_luz.luzes() as Array).is_empty(),
		"na fase escura a placa invisivel nao acende: a luz da saida e a do portao do topo")

	print("-- tocha de parede")
	var tocha: Node2D = load("res://scenes/decoracao.tscn").instantiate() if ResourceLoader.exists("res://scenes/decoracao.tscn") else null
	if tocha == null:
		tocha = Node2D.new()
		tocha.set_script(load("res://scripts/cenario/decoracao.gd"))
	tocha.tipo = TipoDecoracao.TOCHA
	tocha.position = ex.position + Vector2(-40, -40)
	get_tree().current_scene.add_child(tocha)
	await frames(2)
	var lt: Array = tocha.luzes()
	check(tocha.is_in_group("luz") and lt.size() == 1 and lt[0][0] == tocha.global_position + Vector2(0, -9)
		and lt[0][1] >= 60.0 and lt[0][4] == true, "a tocha de parede da 1 luz quente acima da cuia")
	tocha.queue_free()

	print("-- torre: o parallax nao tem mais tochas, so janelas")
	Game.room_goto("fase6")
	await wait_level()
	var par6: Node = node("Parallax")
	check(par6.cenario == 1 and (par6.luzes() as Array).all(func(l): return l[1] == 44.0),
		"luzes do parallax da torre: so janelas (%d)" % (par6.luzes() as Array).size())
	Game.go_to_menu()
	await wait_room("menu")

