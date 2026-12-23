class_name AcoesMenu
extends RefCounted
## O que cada botao dos menus faz (pelo texto do botao) e o ESC / VOLTAR de cada tela.
## Modulo do autoload Game (Game.acoes_menu). Recebe por injecao so o que usa: o estado do jogo,
## o som, o progresso, as configuracoes, a espera de tecla, o layout dos menus e, como Callables
## publicas (ligadas pelo Game antes do primeiro quadro), os passos do fluxo entre menus e fases.

const SOM_VOLTAR := "back"
const BOTOES_DE_VOLTAR: Array[String] = ["VOLTAR", "NÃO"]

# --- fluxo do Game (Callables sem retorno) ----------------------------------
var ao_jogar_fase: Callable  # (indice: int, pelo_menu: bool) : fase da lista
var ao_jogar_sala: Callable  # (sala: String) : partida nova numa sala fora da lista
var ao_ir_ao_menu: Callable  # () : menu principal
var ao_recomecar_fase: Callable  # () : a fase atual de novo
var ao_tentar_de_novo: Callable  # () : fim de jogo -> volta ao ultimo checkpoint com vidas cheias
var ao_proxima_fase: Callable  # () : fase seguinte da lista
var ao_ver_final: Callable  # () : cutscene final
var ao_sair: Callable  # () : fecha o jogo

var _estado: EstadoJogo
var _audio: AudioJogo
var _progresso: ProgressoSalvo
var _config: Configuracoes
var _espera: EsperaTecla
var _layout: LayoutMenus
## texto do botao -> Callable sem argumentos
var _acoes: Dictionary = {}
## game_state -> Callable sem argumentos (o que ESC / VOLTAR faz nessa tela)
var _voltas: Dictionary = {}


func _init(estado: EstadoJogo, audio: AudioJogo, progresso: ProgressoSalvo,
		config: Configuracoes, espera: EsperaTecla, layout: LayoutMenus) -> void:
	_estado = estado
	_audio = audio
	_progresso = progresso
	_config = config
	_espera = espera
	_layout = layout
	_acoes = {
		# menu do mapa (pedido 2026-12-13): JOGAR abre o mapa de fases; apagar o progresso fica
		# em OPCOES (com confirmacao)
		"CONTINUAR": _continuar, "JOGAR": _abrir_mapa, "APAGAR PROGRESSO": _pedir_novo_jogo,
		"SIM": _confirmar_novo_jogo, "NÃO": voltar,
		"CRÉDITOS": _abrir.bind("credits"), "OPÇÕES": _abrir_opcoes,
		"CONTROLES": abrir_aba.bind(LayoutOpcoes.ABA_CONTROLES), "ÁLBUM": _abrir.bind("album"),
		"PADRÃO": _config.restaurar_teclas_padrao, "SAIR": _sair, "VOLTAR": voltar,
		"MENU": _ir_ao_menu,
		# Fim de jogo recomeca a fase com vidas cheias (decisao D3).
		"RECOMEÇAR": _recomecar_fase, "JOGAR DE NOVO": _recomecar_fase,
		"TENTAR DE NOVO": _tentar_de_novo, "PRÓXIMA FASE": _proxima_fase,
		"VER O FINAL": _ver_final,
	}
	_voltas = {
		"pause": _mudar.bind("playing"), "settings": _voltar_das_opcoes,
		"controls": _voltar_das_opcoes, "album": _voltar_para.bind("levels", "ÁLBUM"),
		"levels": _voltar_para.bind("main", "JOGAR"),
		"confirmar_novo": _voltar_para_a_aba_jogo.bind("APAGAR PROGRESSO"),
		"credits": _voltar_dos_creditos, "gameover": _ir_ao_menu, "complete": _ir_ao_menu,
	}


## Botao confirmado (texto do botao). Texto sem acao: nada acontece.
func executar(label: String) -> void:
	var acao: Callable = _acoes.get(label, Callable())
	if acao.is_valid():
		acao.call()


## ESC / VOLTAR: sobe um nivel nos menus. Devolve true se tratou.
func voltar() -> bool:
	var volta: Callable = _voltas.get(_estado.game_state, Callable())
	if not volta.is_valid():
		return false
	volta.call()
	return true


## Tecla ESC (ou o voltar do Android): como voltar(), com o som.
func voltar_pela_tecla() -> bool:
	if not voltar():
		return false
	_audio.tocar_menu(SOM_VOLTAR)
	return true


## Clique ou confirmar num botao do layout: escolher tecla (CONTROLES), abrir sala (laboratorio),
## jogar fase (FASES), aba de OPCOES, chapeu do album ou a acao pelo texto.
func escolher(botao: Dictionary) -> void:
	if botao.has("aba"):
		_audio.tocar_menu("confirm")
		_escolher_aba(botao["aba"])
		return
	if botao.has("chapeu"):
		_audio.tocar_menu("confirm" if _progresso.vestir_chapeu(botao["chapeu"]) else "denied")
		return
	if botao.has("tecla"):
		_audio.tocar_menu("confirm")
		_espera.tecla_esperando = botao["tecla"]
		return
	if botao.has("room"):
		_audio.tocar_menu("confirm")
		ao_jogar_sala.call(botao["room"])
		return
	if botao.has("level"):
		_escolher_fase(botao["level"])
		return
	_audio.tocar_menu(SOM_VOLTAR if botao["label"] in BOTOES_DE_VOLTAR else "confirm")
	executar(botao["label"])


## Seleciona o botao com este texto no menu atual; 0 se ele nao estiver la.
func selecionar_label(label: String) -> void:
	_estado.ui_selection = 0
	var layout := _layout.atual()
	for i in layout.size():
		if layout[i]["label"] == label:
			_estado.ui_selection = i
			return


func _escolher_fase(indice: int) -> void:
	if not _progresso.fase_liberada(indice):
		_audio.tocar_menu("denied")
		return
	_audio.tocar_menu("confirm")
	ao_jogar_fase.call(indice, true)


## CONTINUAR da pausa.
func _continuar() -> void:
	if _estado.game_state == "pause":
		_estado.game_state = "playing"


## NAO ja selecionado: apagar tudo pede um aperto a mais.
func _pedir_novo_jogo() -> void:
	_abrir("confirmar_novo")


func _confirmar_novo_jogo() -> void:
	if _estado.game_state != "confirmar_novo":
		return
	_progresso.apagar()
	_abrir("main")


func _ir_ao_menu() -> void:
	ao_ir_ao_menu.call()


func _recomecar_fase() -> void:
	ao_recomecar_fase.call()


func _tentar_de_novo() -> void:
	ao_tentar_de_novo.call()


func _proxima_fase() -> void:
	ao_proxima_fase.call()


func _ver_final() -> void:
	ao_ver_final.call()


func _sair() -> void:
	ao_sair.call()


func _abrir(estado: String) -> void:
	_estado.abrir(estado)


## O mapa abre na fase em que o jogador parou.
func _abrir_mapa() -> void:
	_abrir("levels")
	_estado.ui_selection = _progresso.fase_atual()


## Lembra de onde OPCOES foi aberta (pausa ou menu principal) para o VOLTAR.
func _abrir_opcoes() -> void:
	_estado.pause_origin = "pause" if _estado.game_state == "pause" else "main"
	abrir_aba(LayoutOpcoes.ABA_TELA)


## Abre a aba de OPCOES com a selecao no nome dela (as abas sao os primeiros botoes do layout).
func abrir_aba(aba: int) -> void:
	_espera.tecla_coluna = 0
	_estado.aba_opcoes = aba
	_estado.game_state = LayoutOpcoes.estado_da_aba(aba)
	_estado.ui_selection = aba


## Aba do lado (dir = -1 ou 1), dando a volta.
func trocar_aba(dir: int) -> void:
	abrir_aba(posmod(_aba_aberta() + dir, LayoutOpcoes.NOMES.size()))


## Aba confirmada ou clicada: abre; se ja era a aberta, desce para a primeira linha dela.
func _escolher_aba(aba: int) -> void:
	if aba != _aba_aberta():
		abrir_aba(aba)
		return
	_estado.ui_selection = LayoutOpcoes.NOMES.size()


func _aba_aberta() -> int:
	return LayoutOpcoes.aba_ativa(_estado.game_state, _estado.aba_opcoes)


func _mudar(estado: String) -> void:
	_estado.game_state = estado


func _voltar_para(estado: String, label: String) -> void:
	_estado.game_state = estado
	selecionar_label(label)


func _voltar_das_opcoes() -> void:
	if _estado.pause_origin == "pause":
		_estado.game_state = "pause"
		_estado.ui_selection = 2  # volta em cima de OPCOES da pausa
		return
	_voltar_para("main", "OPÇÕES")


func _voltar_para_a_aba_jogo(label: String) -> void:
	abrir_aba(LayoutOpcoes.ABA_JOGO)
	selecionar_label(label)


func _voltar_dos_creditos() -> void:
	if not _estado.credits_after_ending:  # veio de OPCOES
		_voltar_para_a_aba_jogo("CRÉDITOS")
		return
	# veio do fim da cutscene: volta ao menu principal
	_estado.credits_after_ending = false
	_estado.abrir("main")
