extends RefCounted
## O que cada botao dos menus faz (pelo texto do botao) e o ESC / VOLTAR de cada tela.
## Recebe o Game por injecao (_init): troca game_state/ui_selection e chama o fluxo de fases dele.

var _jogo: Node
## texto do botao -> Callable sem argumentos
var _acoes: Dictionary = {}
## game_state -> Callable sem argumentos (o que ESC / VOLTAR faz nessa tela)
var _voltas: Dictionary = {}


func _init(jogo: Node) -> void:
	_jogo = jogo
	_acoes = {
		"CONTINUAR": _continuar, "JOGAR": _do_jogo("start_new_game"), "NOVO JOGO": _pedir_novo_jogo,
		"SIM": _confirmar_novo_jogo, "NÃO": voltar, "FASES": _abrir.bind("levels"),
		"CRÉDITOS": _abrir.bind("credits"), "OPÇÕES": _abrir_opcoes,
		"CONFIGURAÇÕES": _abrir_opcoes, "CONTROLES": _abrir_controles, "PADRÃO": _teclas_padrao,
		"SAIR": _sair, "VOLTAR": voltar, "MENU": _do_jogo("go_to_menu"),
		# Fim de jogo recomeca a fase com vidas cheias (decisao D3).
		"RECOMEÇAR": _do_jogo("restart_level"), "JOGAR DE NOVO": _do_jogo("restart_level"),
		"TENTAR DE NOVO": _do_jogo("restart_level"),
		"PRÓXIMA FASE": _do_jogo("go_to_next_level"), "VER O FINAL": _do_jogo("play_ending"),
	}
	_voltas = {
		"pause": _mudar.bind("playing"), "settings": _voltar_das_opcoes,
		"controls": _voltar_para.bind("settings", "CONTROLES"),
		"levels": _voltar_para.bind("main", "FASES"),
		"confirmar_novo": _voltar_para.bind("main", "NOVO JOGO"),
		"credits": _voltar_dos_creditos, "gameover": _do_jogo("go_to_menu"),
		"complete": _do_jogo("go_to_menu"),
	}


## Botao confirmado (texto do botao). Texto sem acao: nada acontece.
func executar(label: String) -> void:
	var acao: Callable = _acoes.get(label, Callable())
	if acao.is_valid():
		acao.call()


## ESC / VOLTAR: sobe um nivel nos menus. Devolve true se tratou.
func voltar() -> bool:
	var volta: Callable = _voltas.get(_jogo.game_state, Callable())
	if not volta.is_valid():
		return false
	volta.call()
	return true


## Clique ou confirmar num botao do layout: escolher tecla (CONTROLES), abrir sala (laboratorio),
## jogar fase (FASES) ou a acao pelo texto.
func escolher(botao: Dictionary) -> void:
	if botao.has("tecla"):
		_jogo.play_sfx("confirm")
		_jogo.tecla_esperando = botao["tecla"]
		return
	if botao.has("room"):
		_jogo.play_sfx("confirm")
		_jogo.jogar_sala(botao["room"])
		return
	if botao.has("level"):
		_escolher_fase(botao["level"])
		return
	_jogo.play_sfx("confirm")
	executar(botao["label"])


## Seleciona o botao com este texto no menu atual (ui_layout); 0 se ele nao estiver la.
func selecionar_label(label: String) -> void:
	_jogo.ui_selection = 0
	var layout: Array = _jogo.ui_layout()
	for i in layout.size():
		if layout[i]["label"] == label:
			_jogo.ui_selection = i
			return


## Metodo do Game como Callable (o Game e injetado como Node: o nome e checado na hora).
func _do_jogo(metodo: String) -> Callable:
	assert(_jogo.has_method(metodo), "Game sem o metodo %s (esperado na fachada game.gd)" % metodo)
	return Callable(_jogo, metodo)


func _escolher_fase(indice: int) -> void:
	if not _jogo.is_level_unlocked(indice):
		_jogo.play_sfx("denied")
		return
	_jogo.play_sfx("confirm")
	_jogo.play_level(indice, true)


func _continuar() -> void:
	if _jogo.game_state == "pause":
		_jogo.game_state = "playing"
		return
	_jogo.continue_game()


## NAO ja selecionado: apagar tudo pede um aperto a mais.
func _pedir_novo_jogo() -> void:
	_abrir("confirmar_novo")


func _confirmar_novo_jogo() -> void:
	if _jogo.game_state != "confirmar_novo":
		return
	_jogo.apagar_progresso()
	_jogo.start_new_game()


func _abrir(estado: String) -> void:
	_jogo.ui_selection = 0
	_jogo.game_state = estado


## Lembra de onde OPCOES foi aberta (pausa ou menu principal) para o VOLTAR.
func _abrir_opcoes() -> void:
	_jogo.pause_origin = "pause" if _jogo.game_state == "pause" else "main"
	_abrir("settings")


func _abrir_controles() -> void:
	_jogo.ui_selection = 0
	_jogo.tecla_coluna = 0
	_jogo.game_state = "controls"


func _teclas_padrao() -> void:
	_jogo.teclas_padrao()
	_jogo.save_settings()


func _sair() -> void:
	_jogo.get_tree().quit()


func _mudar(estado: String) -> void:
	_jogo.game_state = estado


func _voltar_para(estado: String, label: String) -> void:
	_jogo.game_state = estado
	selecionar_label(label)


func _voltar_das_opcoes() -> void:
	if _jogo.pause_origin == "pause":
		_jogo.game_state = "pause"
		_jogo.ui_selection = 2  # volta em cima de OPCOES da pausa
		return
	# a posicao de OPCOES muda com o progresso (JOGAR/CONTINUAR)
	_voltar_para("main", "OPÇÕES")


func _voltar_dos_creditos() -> void:
	if not _jogo.credits_after_ending:  # veio de OPCOES
		_voltar_para("settings", "CRÉDITOS")
		return
	# veio do fim da cutscene: volta ao menu principal
	_jogo.credits_after_ending = false
	_jogo.game_state = "main"
	_jogo.ui_selection = 0
