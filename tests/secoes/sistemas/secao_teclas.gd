class_name SecaoTeclas
extends RefCounted
## Trocar teclas (CONTROLES): InputMap, configuracoes salvas e cancelamentos.

## Indices no layout de CONTROLES (as 4 abas de OPCOES vem antes das acoes).
const LINHA_PULAR := 8
const LINHA_PADRAO := 11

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
	_troca_pelas_configuracoes()
	await _tela_de_controles()
	await _botao_do_controle_cancela()
	await _pausa_cancela()
	await _enter_nao_vira_tecla()
	await _padrao_e_nomes()


func _troca_pelas_configuracoes() -> void:
	print("-- trocar teclas (CONTROLES)")
	Game.mapa_teclas.teclas_padrao()
	verifica.check(_tem("jump", KEY_SPACE) and _tem("pause", KEY_ESCAPE) and _tem("confirm", KEY_ENTER),
		"teclas padrao no InputMap")
	Game.config.definir_tecla("jump", 0, KEY_Z)
	verifica.check(_tem("jump", KEY_Z) and not _tem("jump", KEY_SPACE) and _tem("confirm", KEY_Z),
		"PULAR trocado para Z (e Z confirma nos menus)")
	Game.config.definir_tecla("jump", 0, KEY_X)
	verifica.check(Game.mapa_teclas.teclas["jump"][0] == KEY_X and Game.mapa_teclas.teclas["grab"][0] == KEY_Z and _tem("grab", KEY_Z)
		and not _tem("grab", KEY_X), "tecla de outra acao: as duas trocam de lugar")
	var cfg := ConfigFile.new()
	cfg.load(Game.config.settings_path)
	verifica.check(cfg.get_value("teclas", "jump", []) == [KEY_X, KEY_K], "teclas salvas nas configuracoes")
	Game.mapa_teclas.teclas_padrao()
	Game.config.carregar(OS.has_feature("editor"))
	verifica.check(Game.mapa_teclas.teclas["jump"][0] == KEY_X, "teclas voltam ao abrir o jogo")


func _tela_de_controles() -> void:
	Game.go_to_menu()
	await mundo.wait_room("menu")
	Game.acoes_menu.executar("OPÇÕES")
	Game.acoes_menu.executar("CONTROLES")
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	verifica.check(labels.size() == 13 and labels[LINHA_PULAR] == "PULAR" and labels[-2] == "PADRÃO" and labels[-1] == "VOLTAR",
		"CONTROLES: as 4 abas, 7 acoes, PADRÃO e VOLTAR (%s)" % [labels])
	Game.estado.ui_selection = LINHA_PULAR
	Game.espera_tecla.tecla_coluna = 0
	await comandos.press_key(KEY_RIGHT)
	await comandos.frames(2)
	verifica.check(Game.espera_tecla.tecla_coluna == 1, "direita escolhe a segunda coluna")
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	verifica.check(Game.espera_tecla.tecla_esperando == "jump", "ENTER: espera a tecla nova")
	await comandos.press_key(KEY_L)
	await comandos.frames(4)
	verifica.check(Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"][1] == KEY_L and _tem("jump", KEY_L),
		"apertar L: PULAR ganha L na segunda coluna")
	verifica.check(Game.estado.game_state == "controls" and Game.estado.ui_selection == LINHA_PULAR, "a tecla nova nao mexe no menu")
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	await comandos.press_key(KEY_ESCAPE)
	await comandos.frames(4)
	verifica.check(Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"][1] == KEY_L and Game.estado.game_state == "controls",
		"ESC cancela a troca sem sair da tela")


func _botao_do_controle_cancela() -> void:
	# botao do controle (B nao faz nada nos menus) durante a espera: cancela, como o ESC
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	var esperava := Game.espera_tecla.tecla_esperando == "jump"
	var pular_antes: Array = Game.mapa_teclas.teclas["jump"].duplicate()
	var jb := InputEventJoypadButton.new()
	jb.button_index = JOY_BUTTON_B
	jb.pressed = true
	Input.parse_input_event(jb)
	await arvore.process_frame
	await comandos.frames(1)
	var jb_solta := InputEventJoypadButton.new()
	jb_solta.button_index = JOY_BUTTON_B
	jb_solta.pressed = false
	Input.parse_input_event(jb_solta)
	await arvore.process_frame
	await comandos.frames(4)
	verifica.check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"] == pular_antes
		and Game.estado.game_state == "controls" and Game.estado.ui_selection == LINHA_PULAR,
		"botao do controle cancela a troca sem trocar a tecla nem sair da tela")


func _pausa_cancela() -> void:
	# a acao "pause" apertada direto (botao de pausa do toque) tambem cancela, sem voltar as opcoes
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	var esperava := Game.espera_tecla.tecla_esperando == "jump"
	var pular_antes: Array = Game.mapa_teclas.teclas["jump"].duplicate()
	await arvore.process_frame  # (apertada no quadro de processo: o menu ve o just_pressed)
	Input.action_press("pause")
	await arvore.process_frame
	await comandos.frames(2)
	Input.action_release("pause")
	await arvore.process_frame
	await comandos.frames(4)
	verifica.check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and Game.mapa_teclas.teclas["jump"] == pular_antes
		and Game.estado.game_state == "controls" and Game.estado.ui_selection == LINHA_PULAR,
		"PAUSA cancela a troca sem trocar a tecla nem sair da tela")


func _enter_nao_vira_tecla() -> void:
	# ENTER confirma nos menus: nao pode virar tecla de acao (cancela a espera)
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	var esperava := Game.espera_tecla.tecla_esperando == "jump"
	var pular_antes: Array = Game.mapa_teclas.teclas["jump"].duplicate()
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(4)
	verifica.check(esperava and Game.espera_tecla.tecla_esperando.is_empty() and not _tem("jump", KEY_ENTER)
		and Game.mapa_teclas.teclas["jump"] == pular_antes and Game.estado.game_state == "controls" and Game.estado.ui_selection == LINHA_PULAR,
		"ENTER nao vira tecla de PULAR (cancela a troca)")


func _padrao_e_nomes() -> void:
	Game.estado.ui_selection = LINHA_PADRAO
	await comandos.press_key(KEY_ENTER)
	await comandos.frames(2)
	verifica.check(Game.mapa_teclas.teclas["jump"] == [KEY_SPACE, KEY_K] and _tem("jump", KEY_SPACE), "PADRÃO volta as teclas de fabrica")
	await comandos.press_key(KEY_ESCAPE)
	await comandos.frames(2)
	verifica.check(Game.estado.game_state == "main", "ESC em CONTROLES (uma aba de OPÇÕES) sai das opcoes")
	verifica.check(MapaTeclas.nome_tecla(KEY_SPACE) == "ESPAÇO" and MapaTeclas.nome_tecla(KEY_A) == "A" and MapaTeclas.nome_tecla(KEY_LEFT) == "SETA <",
		"nomes das teclas na tela")
	# os testes seguintes usam as teclas de fabrica, mesmo se algum check acima falhou no meio
	Game.mapa_teclas.teclas_padrao()
	Game.estado.game_state = "main"


func _tem(acao: String, k: int) -> bool:
	return InputMap.action_get_events(acao).any(func(e): return e is InputEventKey and e.physical_keycode == k)
