extends Node
## Tira capturas de cada tela do jogo (no tamanho da janela) para revisar o layout sem jogar.
##   godot --path . res://tests/screenshots.tscn
## (precisa de janela; nao funciona com --headless). Salva em user://screenshots/.

const SHOT_SAVE := "user://screenshot_save.cfg"
const SHOT_SETTINGS := "user://screenshot_settings.cfg"


func _ready() -> void:
	if get_parent() != get_tree().root or name != "Shooter":
		var driver := Node.new()
		driver.name = "Shooter"
		driver.set_script(get_script())
		driver.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(driver)
		return
	_run.call_deferred()


## Quadros de desenho (telas, fades, cutscenes: andam no quadro de processo).
func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## Quadros de fisica: para as esperas de jogabilidade (pato, chefes, vento, camera presa), que
## andam por quadro de fisica. Com a maquina ocupada um quadro de desenho pode ter 0 ou varios
## de fisica, e a captura sairia num momento diferente do pedido.
func quadros_fisica(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func shot(file_name: String) -> void:
	await frames(3)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute("user://screenshots")
	img.save_png("user://screenshots/%s.png" % file_name)
	print("captura: ", file_name, " ", img.get_size())


## Espera o no (chefe) chegar no estado s (ate 300 quadros de fisica). Se nao chegar, avisa no
## console: a captura seguinte vai mostrar outro momento.
func _wait_state(n: Node, s: String) -> void:
	for i in 300:
		if not is_instance_valid(n) or n.corpo.state == s:
			return
		await quadros_fisica(1)
	if is_instance_valid(n):
		print("AVISO: ", s, " nao chegou (", n.name, " ficou em ", n.corpo.state, ")")


## Tecla de verdade (evento), para quem le "just_pressed" (placas).
func _tecla(key: Key, apertada: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = key
	ev.pressed = apertada
	Input.parse_input_event(ev)


func wait_ready() -> void:
	for i in 300:
		await frames(1)
		if not Game.estado.transitioning and (Game.estado.in_level or Game.sala.room == "menu"):
			return


## ms de jogo a 60 quadros por segundo, igual em toda rodada.
func _relogio_de_quadros() -> int:
	return Engine.get_process_frames() * 1000 / 60


func _run() -> void:
	Game.progresso.save_path = SHOT_SAVE
	Game.config.settings_path = SHOT_SETTINGS
	# animacoes da UI pelo relogio de quadros (com --fixed-fps 60 anda no ritmo do relogio real):
	# as capturas dos menus, do HUD e das caixas de texto saem iguais em toda rodada
	Game.ui.relogio_ms = _relogio_de_quadros
	# o jogo ja leu as configuracoes do jogador ao abrir (teclas trocadas, por exemplo):
	# os testes sempre usam as teclas de fabrica
	Game.mapa_teclas.teclas_padrao()
	# as falas que esperam o jogador congelariam as capturas dos chefes: passam sozinhas (a
	# captura 07g mostra uma fala esperando a tecla)
	Game.legendas.falas_automaticas = true
	Game.progresso.carregar()
	Game.go_to_menu()
	await wait_ready()
	await frames(20)  # fim do fade
	await frames(10)
	await shot("01_menu_novo")

	Game.progresso.best = {"tutorial": {"score": 87, "stars": 2, "time": 64.0, "flores": 5, "flores_total": 7,
		"medalha": true}}
	Game.progresso.penas = {"tutorial": true, "fase2": true}
	Game.progresso.bichos = {"galinha": true, "vaca": true, "raposa": true, "jacare_chefe": true, "gaviao_chefe": true}
	Game.progresso.unlocked_count = 2
	await shot("02_menu_com_progresso")
	Game.estado.game_state = "confirmar_novo"
	Game.estado.ui_selection = 0
	await shot("02b_confirmar_novo_jogo")
	Game.estado.game_state = "main"
	Game.progresso.zerado = true
	await shot("02c_menu_depois_de_zerar")
	Game.estado.game_state = "levels"
	await shot("03_fases")
	Game.estado.abrir("album")
	Game.estado.ui_selection = 2
	await shot("03b_album")
	_todas_as_conquistas()
	Game.estado.ui_selection = 3
	await shot("03c_album_completo")
	Game.progresso.best = {"tutorial": {"score": 87, "stars": 2, "time": 64.0}}
	Game.progresso.chapeu = ""
	Game.estado.game_state = "credits"
	await shot("04_creditos")
	Game.estado.pause_origin = "main"
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_TELA)
	await shot("05_configuracoes")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_SOM)
	Game.estado.ui_selection = 4
	await shot("05b_opcoes_som")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_JOGO)
	Game.estado.ui_selection = 4
	await shot("05c_opcoes_jogo")
	Game.acoes_menu.abrir_aba(LayoutOpcoes.ABA_CONTROLES)
	await shot("06_controles")
	Game.estado.ui_selection = 8
	Game.espera_tecla.tecla_coluna = 1
	Game.espera_tecla.tecla_esperando = "jump"
	await shot("06b_controles_esperando_tecla")
	Game.espera_tecla.tecla_esperando = ""

	Game.estado.game_state = "main"
	Game.start_new_game()
	for i in 300:
		await frames(1)
		if not Game.estado.transitioning and Game.sala.room == "cutscene_inicial":
			break
	await frames(10)
	var intro := get_tree().current_scene
	for momento in [[2.5, "06c_intro_passeio"], [5.0, "06c2_intro_cerca"], [9.0, "06d_intro_flor"], [11.8, "06e_intro_sombra"],
			[14.9, "06f_intro_mergulho"], [19.0, "06g_intro_provoca"], [26.5, "06h_intro_torre"],
			[30.4, "06i_intro_guarda_flor"], [33.5, "06j_intro_coragem"]]:
		intro.relogio.t = momento[0]
		await shot(momento[1])
	intro.encerrar()
	await wait_ready()
	await frames(30)
	await shot("07_tutorial_inicio")
	var p := get_tree().get_first_node_in_group("player") as Player
	# olhar para cima e para baixo (segurando a tecla: a camera vai junto)
	p.position = Vector2(200, 304)
	await quadros_fisica(30)
	Input.action_press("up")
	await quadros_fisica(70)
	await shot("07b_olhando_cima")
	Input.action_release("up")
	Input.action_press("down")
	await quadros_fisica(70)
	await shot("07c_olhando_baixo")
	Input.action_release("down")
	await quadros_fisica(40)
	# celeiro de fundo (so na fazenda)
	var fundo: FundoFase = get_tree().current_scene.get_node("Fundo")
	if fundo.celeiro != FundoFase.SEM_CELEIRO:
		p.position = Vector2(fundo.celeiro.x * 16.0 + 48.0, 260)
		await frames(60)
		await shot("07d_tutorial_celeiro_fundo")
	# placa: perto aparece so a setinha; CIMA abre o texto letra a letra
	p.position = Vector2(128, 304)
	await quadros_fisica(30)
	await shot("07e_placa_setinha")
	_tecla(KEY_UP, true)  # (a placa le o "just_pressed" no quadro de processo)
	await frames(2)
	_tecla(KEY_UP, false)
	await quadros_fisica(90)
	await shot("07f_placa_aberta")
	p.position = Vector2(200, 304)
	await quadros_fisica(30)
	# caixa de texto nova: fala com nome, esperando a tecla (setinha piscando no canto)
	Game.legendas.falas_automaticas = false
	Game.legendas.legendar(["PATO: A PATA SUMIU! PRECISO ACHAR A TORRE DO REI GAVIÃO."])
	await frames(90)
	await shot("07g_caixa_texto_fala")
	Game.legendas.pular_todas()
	Game.legendas.falas_automaticas = true
	await frames(5)
	for e in get_tree().get_nodes_in_group("enemy"):
		e.set_physics_process(false)
	for spot in [[Vector2(360, 304), "08_tutorial_pulo_duplo"], [Vector2(740, 176), "09_tutorial_penhasco_degraus"],
			[Vector2(880, 304), "10_tutorial_feno"], [Vector2(1400, 278), "10b_tutorial_laguinho"],
			[Vector2(1700, 272), "11_tutorial_raposa"],
			[Vector2(1958, 272), "11c_tutorial_caixa_murinho"], [Vector2(2168, 256), "11d_tutorial_caixa_paredao"],
			[Vector2(2452, 272), "11e_tutorial_cercado_raposa"], [Vector2(2780, 272), "11h_tutorial_lombada"],
			[Vector2(3044, 272), "12_tutorial_saida"]]:
		p.position = spot[0]
		await frames(45)
		await shot(spot[1])
	# pato carregando a caixa por cima do murinho
	var cx := get_tree().current_scene.get_node("Itens/Caixa2")
	p.position = Vector2(1988, 272)
	p.corpo.xscale = 1
	cx.position = Vector2(2002, 272)
	await quadros_fisica(2)
	cx.pick_up(p)
	p.corpo.carrying = cx
	await frames(30)
	await shot("11i_tutorial_carregando_caixa")
	p.corpo.carrying = null
	cx.drop()
	Game.estado.ui_selection = 1
	Game.estado.game_state = "pause"
	await shot("13_pausa")
	Game.estado.game_state = "playing"
	await frames(2)
	# fim de fase: a placa com seta, a paisagem ja mudando e o pato saindo sozinho
	var saida_t := get_tree().current_scene.get_node("Itens/Saida")
	p.position = saida_t.position + Vector2(-60, 0)
	await quadros_fisica(60)
	await shot("12b_tutorial_paisagem_mudando")
	Game.partida.current_collectibles = 2
	p.position = saida_t.position + Vector2(2, 0)
	await quadros_fisica(50)
	await shot("12c_tutorial_pato_saindo")
	for i in 400:
		await frames(1)
		if Game.estado.game_state == "complete":
			break
	await frames(60)
	await shot("14a_fase_concluida_contando")
	await frames(180)
	await shot("14_fase_concluida")

	Game.acoes_menu.executar("PRÓXIMA FASE")
	await wait_ready()
	await quadros_fisica(25)
	await shot("15_fase1_chegada_andando")
	await quadros_fisica(80)
	await shot("15b_fase1_inicio")
	p = get_tree().get_first_node_in_group("player") as Player
	for spot in [[Vector2(440, 528), "16_fase1_raposa_buracos"], [Vector2(1650, 464), "17_fase1_carroca"],
			[Vector2(4250, 448), "18_fase1_toca"], [Vector2(4750, 512), "18b_fase1_arvore_oca"],
			[Vector2(6700, 384), "19_fase1_ponte_de_cordas"], [Vector2(7250, 384), "20_fase1_meio_grama_umida"],
			[Vector2(8600, 528), "20b_fase1_lama_funda"], [Vector2(9450, 512), "21_fase1_fim_brejo"]]:
		p.position = spot[0]
		await frames(45)
		await shot(spot[1])
	Game.estado.game_state = "gameover"
	Game.estado.ui_selection = 0
	await shot("22_fim_de_jogo")

	# Fase 3 (fase2.tscn): o brejo
	Game.estado.game_state = "playing"
	Game.room_goto("fase2")
	await wait_ready()
	await frames(30)
	await shot("22a_fase2_inicio")
	# controles de toque (celular): soltos e com direita + pulo apertados
	Game.toque.forcar = true
	Game.toque.usando_toque = true
	await frames(2)
	await shot("22a1_toque_solto")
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
	await frames(2)
	await shot("22a2_toque_apertado")
	Game.toque.forcar = false
	Game.toque.usando_toque = false
	Game.toque.soltar_tudo()
	p = get_tree().get_first_node_in_group("player") as Player
	p.position = Vector2(824, 438)
	await frames(40)
	await shot("22b_fase2_boiando")
	p.corpo.swim = "dive"
	p.position = Vector2(840, 480)
	p.corpo.air = 140
	await frames(3)
	await shot("22c_fase2_mergulhado")
	p.corpo.swim = "none"
	for spot in [[Vector2(664, 420), "22c1_fase2_tronco_boiando"], [Vector2(5712, 416), "22d_fase2_ilha_caixa"],
			[Vector2(1100, 438), "22e_fase2_jacare"], [Vector2(1992, 432), "22f_fase2_raizes_mangue"],
			[Vector2(3894, 384), "22f1_fase2_aldeia"], [Vector2(7600, 416), "22f2_fase2_canal"]]:
		p.position = spot[0]
		await frames(30)
		await shot(spot[1])

	# Fase 3: arena do jacare gigante
	Game.estado.game_state = "playing"
	Game.room_goto("fase3")
	await wait_ready()
	await frames(30)
	await shot("22g_fase3_inicio")
	p = get_tree().get_first_node_in_group("player") as Player
	# espera a entrada andando acabar (durante ela o pato volta sozinho para o ponto inicial)
	for i in 240:
		if p.corpo.player_state != "chegando":
			break
		await frames(1)
	p.position = Vector2(SecaoFase3.X0 + 838.0, 304)  # entra: a arena fecha e a tela inteira e a arena
	await quadros_fisica(60)  # espera o deslize da camera
	await shot("22g2_fase3_arena_fechada")
	Game.partida.debug_invincible = true
	p.position = Vector2(SecaoFase3.X0 + 960.0, 290)
	await quadros_fisica(30)
	await shot("22g3_fase3_pato_no_tronco")
	var boss := get_tree().current_scene.get_node("Entidades/JacareGigante")
	Game.partida.debug_invincible = true
	p.position = Vector2(SecaoFase3.X0 + 1072.0, 256)
	await quadros_fisica(60)
	boss.position.x = SecaoFase3.X0 + 1010.0
	boss.ciclo.force_state("aviso", 999)
	boss.position.y = boss.corpo.surface() + boss.corpo.DEEP
	await quadros_fisica(20)
	await shot("22h_fase3_bolhas")
	boss.corpo.target_x = SecaoFase3.X0 + 1072.0
	boss.position.x = SecaoFase3.X0 + 1072.0
	boss.nado.start_leap(p)
	await quadros_fisica(14)
	await shot("22i_fase3_salto")
	# o bote vai para a ponta do tronco em que o pato esta (aviso: bolhas e a boca abrindo)
	p.position = Vector2(SecaoFase3.X0 + 960.0, 290)
	await quadros_fisica(20)
	# fim do aviso (BITE_WARN_TIME 54): faltando 6 quadros a boca ja esta quase escancarada
	boss.ciclo.force_state("mordida_aviso", 56)
	await quadros_fisica(50)
	await shot("22j_fase3_mordida")
	# esquiva: o pato pulou para o tronco vizinho e o bote passa por baixo dele
	p.corpo.player_state = "alive"
	p.corpo.invulnerability_timer = 0
	p.position = Vector2(SecaoFase3.X0 + 880.0, 290)
	boss.corpo.state = "mordida_aviso"
	boss.corpo.timer = 999
	boss.corpo.dir = 1
	boss.position = Vector2(SecaoFase3.X0 + 917.0, boss.corpo.surface())
	await quadros_fisica(30)
	await shot("22j0_fase3_esquiva_tronco_vizinho")
	# fase 2: a rabada (cauda erguida) e a onda correndo para o pato
	p.corpo.player_state = "alive"
	p.corpo.invulnerability_timer = 0
	p.position = Vector2(SecaoFase3.X0 + 1120.0, 290)
	boss.hp = 3
	boss.position = Vector2(SecaoFase3.X0 + 1000.0, boss.corpo.surface())
	boss.ciclo.force_state("rabada")
	await quadros_fisica(12)
	await shot("22j1_fase3_rabada_erguida")
	await quadros_fisica(40)
	await shot("22j2_fase3_onda")
	boss.rabada.apagar_onda()
	# fase 3: investida pela superficie e o tonto no tronco
	boss.hp = 1
	boss.corpo.dir = -1
	boss.position = Vector2(SecaoFase3.X0 + 1262.0, boss.corpo.surface())
	boss.ciclo.force_state("investida", 999)
	await quadros_fisica(6)
	await shot("22j3_fase3_investida")
	await quadros_fisica(40)
	await shot("22j4_fase3_tonto_no_tronco")
	boss.mordida.solta_tronco()
	boss.hp = 5
	# pulou fora: a boca crava na ponta do tronco (preso, estrelinhas): so os dentes ficam na
	# frente da madeira e o pato parado na ponta do tronco nao e coberto pela cabeca
	boss._hurt_until = -1
	p.corpo.player_state = "alive"
	p.position = Vector2(SecaoFase3.X0 + 842.0, 330)
	p.corpo.swim = "dive"
	boss.ciclo.force_state("preso", 999)
	await quadros_fisica(10)
	await shot("22k_fase3_preso_no_tronco")
	var tr_mordido: TroncoBoiando = boss.mordida.tronco
	p.corpo.swim = "none"
	p.position = Vector2(tr_mordido.get_rect().position.x + 36.0 if boss.corpo.dir == 1 else tr_mordido.get_rect().end.x - 36.0, 296)
	p.corpo.spdv = 0.0
	await quadros_fisica(20)
	await shot("22k0_fase3_pato_na_ponta_do_tronco_mordido")
	boss.hp = 1
	p.corpo.player_state = "alive"  # (a mordida acima pode ter deixado o pato no recuo do dano)
	p.corpo.invulnerability_timer = 0
	p.corpo.spdh = 0.0
	p.position = Vector2(boss.position.x, boss.position.y - 22.0)
	p.corpo.spdv = 3.0
	await quadros_fisica(30)
	await shot("22k1_fase3_jacare_desmaiando")
	await quadros_fisica(90)
	p.position = Vector2(boss.position.x + 4.0, boss.get_rect().position.y - 8.0)
	p.corpo.spdv = 0.0
	await quadros_fisica(40)
	await shot("22k2_fase3_pato_no_jacare_desmaiado")
	# fim da fase3 (perto da placa de saida): a emenda com o comeco da fase4
	p.position = Vector2(SecaoFase3.X0 + 1528.0, 300)
	p.corpo.spdv = 0.0
	await quadros_fisica(60)
	await shot("22k3_fase3_fim_brejo")

	# Fase 5 (fase4): o corredor do rei
	Game.estado.game_state = "playing"
	Game.room_goto("fase4")
	await wait_ready()
	await quadros_fisica(25)
	await shot("22l_fase4_chegada_andando")
	p = get_tree().get_first_node_in_group("player") as Player
	await quadros_fisica(80)
	await shot("22l0_fase4_brejo_entrada_torre")  # o comeco: a lama do brejo virando a torre
	p.position = Vector2(260, 544)
	await quadros_fisica(40)
	await shot("22l1_fase4_porta_da_torre")
	# gaviaozinho novo: patrulha baixa e o "!" crescendo enquanto ele olha o pato
	var gv := get_tree().current_scene.get_node("Entidades/Gaviaozinho1")
	gv.position = Vector2(gv.corpo.start_x, gv.corpo.cruise_y)
	gv.corpo.dir = 1
	gv.corpo.cooldown = 0
	gv.corpo.state = "voo"
	Game.partida.debug_invincible = true
	p.position = Vector2(gv.corpo.start_x + 44.0, 496)
	gv.corpo.avistar = 24.0
	await quadros_fisica(2)
	await shot("22l2_fase4_gaviaozinho_avistando")
	for i in 120:
		if gv.corpo.state == "investida":
			break
		await quadros_fisica(1)
	await quadros_fisica(6)
	await shot("22l3_fase4_gaviaozinho_investida")
	for i in 120:
		if gv.corpo.state == "recuperacao":
			break
		await quadros_fisica(1)
	await quadros_fisica(10)
	await shot("22l4_fase4_gaviaozinho_recuperacao")
	Game.partida.debug_invincible = false
	for e in get_tree().get_nodes_in_group("enemy"):
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)
	for pt in [[Vector2(582, 528), "22m_fase4_escada"], [Vector2(992, 544), "22n_fase4_chave_porta"],
			[Vector2(1128, 544), "22n1_fase4_checkpoint_invisivel"],
			[Vector2(6040, 544), "22o_fase4_caixa_placa"], [Vector2(3300, 544), "22p_fase4_plataforma"]]:
		p.position = pt[0]
		p.corpo.player_state = "alive"
		await frames(70)
		await shot(pt[1])
	var saida4 := get_tree().current_scene.get_node("Itens/Saida")
	p.position = saida4.position + Vector2(-40, 0)
	await quadros_fisica(60)
	await shot("22q_fase4_placa_tapete_tochas")

	# Fase 6 (fase5): a sala do trono e o duelo
	Game.estado.game_state = "playing"
	Game.room_goto("fase5")
	await wait_ready()
	await frames(70)
	await shot("22r_fase5_inicio")
	p = get_tree().get_first_node_in_group("player") as Player
	var rei := get_tree().current_scene.get_node("Entidades/Gaviao")
	p.position = Vector2(1260 + SecaoFase5.X0, 240 + SecaoFase5.Y0)
	await _wait_state(rei, "fala")
	await quadros_fisica(60)
	await shot("22s_fase5_rei_fala")
	Game.legendas.pular_todas()  # a fala que espera o jogador nao fica aberta por cima do duelo
	rei.ciclo.force_state("atordoado", 999)
	await quadros_fisica(10)
	await shot("22t_fase5_rei_tonto")
	rei.hp = 1
	rei._hurt_until = -1
	p.position = Vector2(rei.position.x, 198 + SecaoFase5.Y0)
	p.corpo.spdv = 2.0
	await quadros_fisica(40)
	await shot("22u_fase5_rei_desafia")
	for i in 300:  # o Rei foge voando e some (ou desiste de esperar)
		if not is_instance_valid(rei):
			break
		await quadros_fisica(1)
	for i in 700:
		await quadros_fisica(1)
		if get_tree().get_first_node_in_group("chave_rei") != null and not is_instance_valid(rei):
			break
	await frames(40)
	await shot("22v_fase5_chave_dourada")
	p.position = Vector2(1620 + SecaoFase5.X0, 224 + SecaoFase5.Y0)
	await frames(60)
	await shot("22w_fase5_subida_saida")  # depois do Rei, a escadinha ate a placa
	p.position = Vector2(1690 + SecaoFase5.X0, 192 + SecaoFase5.Y0)
	await frames(60)
	await shot("22w1_fase5_placa_no_alto")

	# Fase 7 (fase6): a escadaria de escadas vai-e-volta
	Game.estado.game_state = "playing"
	Game.room_goto("fase6")
	await wait_ready()
	await quadros_fisica(25)
	await shot("22x_fase6_chegada")
	p = get_tree().get_first_node_in_group("player") as Player
	await quadros_fisica(80)
	await shot("22x1_fase6_salao_decorado")  # velas, caixotes, barril e estante no salao
	p.position = Vector2(300, 896 + SecaoFase6.Y0)
	await quadros_fisica(40)
	await shot("22x2_fase6_decoracao_meio")
	p.position = Vector2(440, 256 + SecaoFase6.Y0)
	await quadros_fisica(40)
	await shot("22x3_fase6_decoracao_topo")
	for b in get_tree().get_nodes_in_group("ave"):
		b.set_physics_process(false)
		b.position = Vector2(-500, -500)
	# escadas vai-e-volta numa camada so: subindo o 1o lance e virando no patamar
	p.position = Vector2(520, 1216 + SecaoFase6.Y0)
	Input.action_press("right")
	await quadros_fisica(20)
	Input.action_release("right")
	await shot("22y_fase6_lance")
	p.position = Vector2(600, 1136 + SecaoFase6.Y0)
	Input.action_press("left")
	await quadros_fisica(30)
	Input.action_release("left")
	await shot("22z_fase6_virada_patamar")
	p.position = Vector2(592, 976 + SecaoFase6.Y0)  # em cima da pedra 1
	await quadros_fisica(15)
	await shot("23a_fase6_pedra_tremendo")
	p.position = Vector2(520, 256 + SecaoFase6.Y0)
	await quadros_fisica(40)
	await shot("23a1_fase6_topo_tapete")

	# Fase 8 (fase7): vento forte
	Game.estado.game_state = "playing"
	Game.room_goto("fase7")
	await wait_ready()
	await quadros_fisica(110)
	await shot("23b_fase7_inicio")
	p = get_tree().get_first_node_in_group("player") as Player
	for b in get_tree().get_nodes_in_group("ave"):
		b.set_physics_process(false)
		b.position = Vector2(-500, -500)
	for lugar: Array in [[Vector2(328, 2704), "23c_fase7_alavanca"], [Vector2(488, 2160), "23c1_fase7_muralha"],
			[Vector2(440, 1712), "23c2_fase7_lua"], [Vector2(344, 1488), "23c3_fase7_cestos"],
			[Vector2(400, 992), "23c4_fase7_chamine"], [Vector2(760, 192), "23c5_fase7_salao_do_alto"]]:
		p.position = lugar[0]
		await quadros_fisica(40)
		await shot(lugar[1])

	Game.estado.game_state = "playing"
	Game.room_goto("fase8")
	await wait_ready()
	await frames(30)
	await shot("23d_fase8_inicio")
	p = get_tree().get_first_node_in_group("player") as Player
	for b in get_tree().get_nodes_in_group("ave"):
		b.set_physics_process(false)
		b.position = Vector2(-500, -500)
	for lugar: Array in [[Vector2(640, 1904), "23e_fase8_baldes"], [Vector2(440, 1504), "23e1_fase8_roda"],
			[Vector2(480, 896), "23e2_fase8_poco"]]:
		p.position = lugar[0]
		await quadros_fisica(40)
		await shot(lugar[1])
	var poco := get_tree().current_scene.get_node("Agua/AguaDoPoco") as AguaPoco
	p.position = Vector2(480, 2430)
	poco.set_active(true)
	while not poco.parado():
		await quadros_fisica(1)
	p.position = Vector2(480, 2440)
	await quadros_fisica(60)
	await shot("23e3_fase8_galerias_alagadas")
	# o alto: o Rei desce pela claraboia, provoca e some; musica tensa e camera no portao
	p.corpo.player_state = "alive"
	p.position = Vector2(264, 192)
	p.corpo.spdv = 0.0
	await quadros_fisica(10)
	var rei_p := get_tree().current_scene.get_node("Entidades/ReiPassagem")
	if rei_p.estado == "espera":
		rei_p._comeca(p)  # (garante a passagem na captura, como se o pato pisasse no gatilho)
	for i in 200:
		if rei_p.estado == "fala":
			break
		await quadros_fisica(1)
	await quadros_fisica(20)
	await shot("23f0_fase8_rei_passa")
	for i in 400:
		if rei_p.estado == "fim":
			break
		await quadros_fisica(1)
	await quadros_fisica(40)
	p.position = Vector2(264, 192)
	await frames(40)
	await shot("23f_fase8_vao_final")
	var porta9 := get_tree().current_scene.get_node("Mecanicas/PortaTopo")
	p.position = porta9.position + Vector2(-70, 0)
	await quadros_fisica(40)
	await shot("23f1_fase8_sala_porta")
	Game.progresso.chave_rei = true
	p.position = porta9.position + Vector2(-30, 0)
	Input.action_press("right")
	for i in 120:
		if porta9.estado == "abrindo" and porta9._t > 50:
			break
		await quadros_fisica(1)
	Input.action_release("right")
	await quadros_fisica(10)
	await shot("23f2_fase8_porta_abrindo")

	# Fase 10 (fase_final): terraco, telhados, viveiro, revoada e chefe
	Game.estado.game_state = "playing"
	Game.room_goto("fase_final")
	await wait_ready()
	await quadros_fisica(30)
	await shot("23g_1_final_na_casinha")  # o pato sai da casinha da escada pelo tapete
	p = get_tree().get_first_node_in_group("player") as Player
	p.position = Vector2(570, 400)
	await quadros_fisica(60)
	await shot("23g_final_gaiola")  # terraco a ceu aberto, tarde sombria
	p.position = Vector2(4128, 416)
	await quadros_fisica(30)
	await shot("23g2_final_viveiro")
	var hawk := get_tree().current_scene.get_node("Entidades/Gaviao")
	p.position = Vector2(300 + 7856, 320)
	for i in 1200:  # as falas do Rei antes da luta (passam sozinhas: falas_automaticas) levam alguns segundos
		if not is_instance_valid(hawk) or not hawk.corpo.state in ["espera", "fala"]:
			break
		await quadros_fisica(1)
	await _wait_state(hawk, "aviso")
	await quadros_fisica(10)
	await shot("23h_final_aviso_mergulho")
	await _wait_state(hawk, "mergulho")
	await quadros_fisica(8)
	await shot("23i_final_mergulho")
	hawk.position = Vector2(222 + 7856, 311)
	hawk.corpo.dir = 1
	hawk.ciclo.force_state("carga_aviso", 20)
	p.position = Vector2(248 + 7856, 272)
	await quadros_fisica(10)
	await shot("23j_final_carga_aviso")
	await _wait_state(hawk, "investida")
	await quadros_fisica(16)
	await shot("23k_final_investida")
	p.position = Vector2(hawk.position.x + 6.0, hawk.position.y - 14.0)
	p.corpo.spdv = 4.0
	await quadros_fisica(3)
	await shot("23k1_final_pisao_na_investida")
	hawk._hurt_until = -1
	hawk.position = Vector2(470 + 7856, 312)
	hawk.ciclo.force_state("atordoado", 999)
	await _wait_state(hawk, "atordoado")
	await quadros_fisica(10)
	await shot("23l_final_atordoado")
	# a caixa arremessada atordoa o Rei no voo: ele despenca (caindo) e fica tonto no chao
	hawk._hurt_until = -1
	p.position = Vector2(330 + 7856, 320)
	p.corpo.spdv = 0.0
	await quadros_fisica(30)
	hawk._hurt_until = -1
	hawk.position = Vector2(370 + 7856, 258)
	hawk.ciclo.force_state("voo", 999)
	var cx_f := get_tree().current_scene.get_node("Itens/Caixa1")
	cx_f.position = hawk.position + Vector2(-10, 8)
	cx_f.corpo.state = "thrown"
	cx_f.acerto.acertado = null
	cx_f.corpo.vel = Vector2(3.5, -1)
	p.position = Vector2(330 + 7856, 320)
	await quadros_fisica(6)
	await shot("23l1_final_caixa_atordoa")
	await _wait_state(hawk, "atordoado")
	await quadros_fisica(10)
	await shot("23l2_final_tonto_pela_caixa")
	p.position = Vector2(256 + 7856, 272)  # em cima de um meio-bloco da arena
	await quadros_fisica(30)
	await shot("23l3_final_meio_bloco")
	hawk.hp = 6
	hawk._hurt_until = -1
	hawk.ciclo.force_state("atordoado", 999)
	p.position = Vector2(hawk.position.x, 278)
	p.corpo.spdv = 2.0
	await quadros_fisica(30)
	await shot("23m_final_etapa2")
	Game.partida.debug_invincible = false

	# Cutscene final
	Game.play_ending()
	for i in 300:
		await frames(1)
		if not Game.estado.transitioning and Game.sala.room == "cutscene_final":
			break
	await frames(20)
	var cs := get_tree().current_scene
	for moment in [[2.5, "23n_cutscene_chegada"], [4.6, "23o_cutscene_pata_ve"],
			[8.5, "23p_cutscene_encontro"], [13.0, "23q_cutscene_por_do_sol"], [19.8, "23r_cutscene_fim"]]:
		cs.relogio.t = moment[0]
		await shot(moment[1])
	cs.relogio.t = RoteiroFinal.DURATION - 0.05
	for i in 300:
		await frames(1)
		if not Game.estado.transitioning and Game.sala.room == "menu":
			break
	await frames(20)
	await shot("23s_creditos_fim")
	Game.estado.credits_after_ending = false

	# Laboratorio de mecanicas (Fase 4)
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await wait_ready()
	await frames(20)
	await shot("23_lab_caixa_placa_porta")
	p = get_tree().get_first_node_in_group("player") as Player
	var cx2 := get_tree().current_scene.get_node("Itens/Caixa2")
	p.position = Vector2(256, 336)
	p.corpo.xscale = 1
	await frames(5)
	cx2.pick_up(p)
	p.corpo.carrying = cx2
	await frames(20)
	await shot("24_lab_carregando")
	p.corpo.carrying = null
	cx2.drop()
	p.position = Vector2(470, 288)
	await frames(60)
	await shot("25_lab_plataforma_agua")
	Game.estado.game_state = "main"
	Game.go_to_menu()
	await wait_ready()
	await frames(20)  # fim do fade
	Game.estado.game_state = "levels"
	await shot("26_fases")
	Game.estado.game_state = "controls"
	await shot("27_controles")

	for f in [SHOT_SAVE, SHOT_SETTINGS]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	get_tree().quit()


## Album cheio: todas as penas, medalhas, flores e fases sem dano, e todos os bichos.
func _todas_as_conquistas() -> void:
	for f: Dictionary in Game.fases.lista:
		Game.progresso.penas[f["id"]] = true
		Game.progresso.best[f["id"]] = {"score": 100, "stars": 3, "time": 60.0, "flores": 4,
			"flores_total": 4, "medalha": true, "ileso": true}
	for id in BichosAlbum.IDS:
		Game.progresso.bichos[id] = true
	Game.progresso.chapeu = Chapeus.CAVALEIRO
