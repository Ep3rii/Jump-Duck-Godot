extends "res://scripts/nucleo/game/fachada_modulos.gd"
## Autoload "Game" (o obj_game_manager do GameMaker). O estado global fica em estado_jogo.gd;
## progresso salvo, configuracoes, teclas, som, legendas e menus ficam nos modulos de
## scripts/nucleo/game/, expostos com os nomes antigos por fachada_modulos.gd. Aqui: ciclo de
## vida (_ready, entrada, quadro de fisica) e o fluxo entre menus, cutscenes e fases (o desenho
## dos menus e do HUD fica em ui.gd).

const UIScript := preload("res://scripts/interface/ui.gd")
const Sfx := preload("res://scripts/nucleo/sfx.gd")
const ToqueScript := preload("res://scripts/interface/toque.gd")
const CortinaFade := preload("res://scripts/nucleo/game/cortina_fade.gd")
const TeclasDepuracao := preload("res://scripts/nucleo/game/teclas_depuracao.gd")

const ENDING_SCENE := "cutscene_final"
## Cutscene do comeco (o Rei Gaviao leva a Pata): abre o jogo novo e termina no tutorial.
const INTRO_SCENE := "cutscene_inicial"
const FADE_TIME := 0.2
## Camadas de CanvasLayer: menus/HUD, controles de toque acima deles e o fade acima de tudo.
const CAMADA_UI := 10
const CAMADA_TOQUE := 15
const CAMADA_FADE := 20

var _fade := CortinaFade.new()
var _depuracao := TeclasDepuracao.new(self)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Particulas e ambiente contam quadros de desenho: 60 por segundo em qualquer monitor.
	Engine.max_fps = 60
	_teclas.registrar_acoes()
	AudioJogo.criar_barramentos()
	_load_settings()
	load_progress()
	TelaJanela.limitar_tamanho_minimo()
	TelaJanela.configurar_raiz(get_tree().root, TELA)
	_nova_camada(CAMADA_UI).add_child(UIScript.new())  # menus na grade de 320x180, centrada
	toque = ToqueScript.new()
	_nova_camada(CAMADA_TOQUE).add_child(toque)
	_nova_camada(CAMADA_FADE).add_child(_fade)
	add_child(_audio)
	apply_settings()
	# Sintetiza todos os sons agora (e nao no primeiro play_sfx, no meio do jogo).
	Sfx.aquecer()


## O jogo perdeu o foco (alt-tab) ou o celular foi para segundo plano: pausa a fase.
func _notification(what: int) -> void:
	if what != NOTIFICATION_APPLICATION_FOCUS_OUT and what != NOTIFICATION_APPLICATION_PAUSED:
		return
	if not in_level or game_state != "playing" or transitioning or saindo:
		return
	_abrir_pausa()
	if toque != null:
		toque.call("soltar_tudo")  # (toque e Node2D: o metodo vem de toque.gd)


func _input(event: InputEvent) -> void:
	var resultado := _espera.processar_evento(event, Engine.get_physics_frames())
	if resultado == EsperaTecla.Resultado.TRATADO:
		get_viewport().set_input_as_handled()
	if resultado != EsperaTecla.Resultado.IGNORADO:
		return
	if not OS.is_debug_build() or not in_level or transitioning:
		return
	var key := event as InputEventKey
	if key != null and key.pressed and not key.echo:
		_depuracao.apertou(key.physical_keycode)


func _physics_process(delta: float) -> void:
	_tela.aplicar_redimensionamento()
	_passo_legendas(delta)
	if transitioning or _menu_esperando_tecla():
		return
	if in_level and level_started and game_state == "playing" and not saindo \
			and not dialogo_congelado:
		level_elapsed_seconds += delta
	var esc := Input.is_action_just_pressed("pause")
	if in_level and game_state == "playing" and esc:
		_abrir_pausa()
		return
	# START do controle e pause e confirm ao mesmo tempo: nos menus ele confirma; na pausa despausa
	if esc and (not Input.is_action_just_pressed("confirm") or game_state == "pause") \
			and _handle_back():
		return
	_navegacao.passo(_entrada_do_menu())


# ---------------------------------------------------------------- fluxo de fases
## Troca de cena com fade. Pausa tudo enquanto a tela esta escura.
func room_goto(room_name: String) -> void:
	if transitioning:
		return
	transitioning = true
	in_level = false
	level_started = false
	_update_pause()
	await _fade.escurecer(FADE_TIME)
	get_tree().change_scene_to_file("res://scenes/%s.tscn" % room_name)
	await get_tree().scene_changed
	transitioning = false
	_update_pause()
	_fade.clarear(FADE_TIME)


## Partida nova direto numa sala fora da lista de fases (o laboratorio, pelo menu FASES).
func jogar_sala(room_name: String) -> void:
	_reset_run()
	game_state = "playing"
	room_goto(room_name)


func start_new_game() -> void:
	_reset_run()
	game_state = "cutscene"
	ui_selection = 0
	room_goto(INTRO_SCENE)


## Fim da cutscene inicial (ou pulou): comeca o tutorial.
func finish_intro() -> void:
	play_level(0)


## Comeca uma partida a partir da fase 'index' (selecao de fases / continuar).
## 'pelo_menu': entrada vinda do menu principal (JOGAR, CONTINUAR, FASES). Entrar na fase 1
## (a fazenda, indice 0) pelo menu sempre passa pela cutscene inicial, que termina chamando
## finish_intro -> play_level(0) sem a flag. Recomecar (restart_level) nunca passa por aqui.
func play_level(index: int, pelo_menu := false) -> void:
	if index < 0 or index >= levels.size():
		return
	if pelo_menu and index == 0:
		start_new_game()
		return
	jogar_sala(levels[index]["id"])


## Continua da fase liberada mais adiante. Se a ultima fase ja foi concluida mas a cutscene
## final nao foi vista (saiu pelo MENU), vai direto para ela.
func continue_game() -> void:
	if final_concluido and not zerado:
		_reset_run()
		play_ending()
		return
	play_level(clampi(unlocked_count - 1, 0, levels.size() - 1), true)


## Recomeca a fase atual (fim de jogo, pausa, "jogar novamente", F3).
## Vidas cheias se tinham acabado; um resultado ja registrado desta fase e descartado.
func restart_level() -> void:
	if current_level_name.is_empty():
		return
	if level_history.size() > 0 and level_history[-1]["level_name"] == current_level_name:
		level_history.pop_back()
		total_score = Pontuacao.total(level_history)
	_ir_para_fase(current_level_name)


func go_to_next_level() -> void:
	var next := next_level_id()
	if next.is_empty():
		go_to_menu()
		return
	_ir_para_fase(next)


## Cutscene final (o pato encontra a Pata no topo da torre).
func play_ending() -> void:
	game_state = "cutscene"
	ui_selection = 0
	room_goto(ENDING_SCENE)


## Fim da cutscene (ou pulou): creditos com "FIM" sobre o menu.
func finish_ending() -> void:
	if not zerado:
		zerado = true
		save_progress()
	credits_after_ending = true
	game_state = "credits"
	ui_selection = 0
	room_goto("menu")


func go_to_menu() -> void:
	game_state = "main"
	ui_selection = 0
	room_goto("menu")


## Chamado pela cena de menu (menu.gd).
func leave_level() -> void:
	in_level = false
	level_started = false
	musica_tensa(false, true)
	_update_pause()


## Chamado por level.gd quando a fase esta pronta (todos os filhos ja rodaram _ready).
func begin_level(level: Level) -> void:
	in_level = true
	current_level_name = level.level_id
	_zerar_estado_da_fase()
	_legendas.limpar()
	musica_tensa(false, true)  # recomecar/morrer de vez: volta a musica normal
	total_collectibles = maxi(1, _flores_da_fase(level))
	level_started = true
	# Rodar a cena da fase direto pelo editor (F6) cai aqui com o estado "main".
	if game_state == "main":
		game_state = "playing"
	_update_pause()


func finish_level() -> void:
	if not level_started or player_lives <= 0:
		return
	var resultado := Pontuacao.resultado_fase(current_level_name, level_elapsed_seconds,
		current_collectibles, total_collectibles)
	level_history.append(resultado)
	total_score = Pontuacao.total(level_history)
	_registrar_progresso(resultado)
	level_started = false
	ui_selection = 0
	game_state = "complete"
	play_sfx("complete")
	Registro.info("fase_concluida", {"fase": current_level_name, "pontos": resultado["score"]})


func _nova_camada(camada: int) -> CanvasLayer:
	var layer := CanvasLayer.new()
	layer.layer = camada
	add_child(layer)
	return layer


func _abrir_pausa() -> void:
	pause_origin = "playing"
	ui_selection = 0
	game_state = "pause"


## Relogio das legendas: corre nos menus, nas cutscenes e jogando; para na pausa e no fade
## (fala congelada com a pausa aberta em CONFIGURACOES/CONTROLES: o relogio tambem para).
func _passo_legendas(delta: float) -> void:
	var menu_da_pausa := in_level and dialogo_congelado and game_state != "playing"
	if game_state == "pause" or menu_da_pausa or (get_tree().paused and not dialogo_congelado):
		return
	var l := _legendas.passo(delta, in_level)
	_atualizar_dialogo()
	if l.is_empty() or not l["espera"]:
		return
	# (START do controle e pausa e confirm ao mesmo tempo: ai so pausa)
	if not transitioning and game_state in ["playing", "cutscene"] \
			and not Input.is_action_just_pressed("pause") \
			and (Input.is_action_just_pressed("confirm") or Input.is_action_just_pressed("jump")):
		avancar_legenda()


## CONTROLES esperando a tecla nova (ou a tecla acabou de chegar): o menu nao reage a ela.
## O voltar do Android (toque.gd aperta a acao pause, sem evento) cancela a espera.
func _menu_esperando_tecla() -> bool:
	var quadro := Engine.get_physics_frames()
	if _espera.esperando() and Input.is_action_just_pressed("pause"):
		_espera.cancelar(quadro)
	if not _espera.bloqueando_menu(quadro):
		return false
	_navegacao.lembrar_mouse(Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))
	return true


## Teclas e mouse deste quadro para a navegacao. O mouse vem em pixels da tela do jogo
## (384x216); os botoes estao na grade de 320x180.
func _entrada_do_menu() -> Dictionary:
	return {
		"mouse": get_viewport().get_mouse_position() - UI_OFS,
		"mouse_down": Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT),
		"confirm": Input.is_action_just_pressed("confirm"),
		"left": Input.is_action_just_pressed("left"),
		"right": Input.is_action_just_pressed("right"),
		"up": Input.is_action_just_pressed("up"),
		"down": Input.is_action_just_pressed("down"),
	}


## Recomecar ou seguir para a proxima: vidas cheias se tinham acabado.
func _ir_para_fase(id: String) -> void:
	if player_lives <= 0:
		player_lives = max_lives
	invulnerability_remaining = 0
	game_state = "playing"
	room_goto(id)


func _flores_da_fase(level: Level) -> int:
	var flores := 0
	for flor in get_tree().get_nodes_in_group("flor"):
		if level.is_ancestor_of(flor):
			flores += 1
	return flores
