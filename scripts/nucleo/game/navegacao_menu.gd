class_name NavegacaoMenu
extends RefCounted
## Navegacao nos menus com teclado, controle e mouse, a cada quadro de fisica: move a selecao,
## ajusta as linhas de OPCOES, troca a coluna em CONTROLES e confirma o botao escolhido.
## Modulo do autoload Game. Recebe por injecao so o que usa (estado do jogo, acoes e layout dos
## menus, configuracoes, espera de tecla e som); as teclas apertadas chegam em 'entrada'.

## Em CONTROLES as caixas das 2 teclas comecam em x 149 e 214: clicar antes daqui e a 1a coluna.
## Telas em que ESQUERDA/DIREITA tambem andam entre os botoes: a fileira do menu principal e os
## marcos do mapa da aventura (FASES).
## Telas com botoes lado a lado: ESQUERDA/DIREITA tambem mudam a selecao (fim de fase e fim de
## jogo: fileira de botoes; pedido 2026-12-13).
const TELAS_DE_LADO: Array[String] = ["main", "levels", "complete", "gameover"]
const X_SEGUNDA_COLUNA := 212.0

var _estado: EstadoJogo
var _acoes: AcoesMenu
var _layout: LayoutMenus
var _config: Configuracoes
var _espera: EsperaTecla
var _audio: AudioJogo
var _ultimo_mouse := Vector2(-1, -1)
var _mouse_antes := false
var _estado_antes := ""
var _selecao_antes := -1


func _init(estado: EstadoJogo, acoes: AcoesMenu, layout: LayoutMenus, config: Configuracoes,
		espera: EsperaTecla, audio: AudioJogo) -> void:
	_estado = estado
	_acoes = acoes
	_layout = layout
	_config = config
	_espera = espera
	_audio = audio


## Teclas e mouse deste quadro, no formato de passo(). mouse: em pixels da grade dos menus
## (320x180; a tela do jogo e 384x216, ver TelaJanela.UI_OFS).
static func entrada_do_quadro(mouse: Vector2) -> Dictionary:
	return {
		"mouse": mouse,
		"mouse_down": Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT),
		"confirm": Input.is_action_just_pressed("confirm"),
		"left": Input.is_action_just_pressed("left"),
		"right": Input.is_action_just_pressed("right"),
		"up": Input.is_action_just_pressed("up"),
		"down": Input.is_action_just_pressed("down"),
	}


## Guarda o botao do mouse sem navegar (quadros em que o menu ignora as teclas).
func lembrar_mouse(mouse_down: bool) -> void:
	_mouse_antes = mouse_down


## entrada: {"mouse": Vector2 (grade de 320x180), "mouse_down": bool, "confirm": bool,
## "left": bool, "right": bool, "up": bool, "down": bool} (apertados neste quadro).
func passo(entrada: Dictionary) -> void:
	var mouse: Vector2 = entrada["mouse"]
	var mouse_moved := mouse != _ultimo_mouse
	_ultimo_mouse = mouse
	var mouse_down: bool = entrada["mouse_down"]
	var clique := mouse_down and not _mouse_antes
	_mouse_antes = mouse_down
	# pedido: o que este quadro pede (esquerda/direita e o botao acionado, -1 = nenhum)
	var pedido := {"left": entrada["left"], "right": entrada["right"], "action": -1}
	var layout := _layout.atual()
	if not layout.is_empty():
		var lados := _estado.game_state in TELAS_DE_LADO
		_mover_com_setas(layout.size(), entrada["up"] or (lados and entrada["left"]),
			entrada["down"] or (lados and entrada["right"]))
		for i in layout.size():
			_mouse_no_botao(i, layout[i], mouse, mouse_moved, clique, pedido)
		if entrada["confirm"]:
			_confirmar(pedido)
	_bipe_se_a_selecao_mudou(layout.size())
	_trocar_coluna(pedido)
	if _ajustando() and _estado.ui_selection < Configuracoes.SETTINGS_ADJUST_ROWS:
		_ajustar(pedido)
	var action: int = pedido["action"]
	if action >= 0:
		_acoes.escolher(layout[action])


func _ajustando() -> bool:
	return _estado.game_state == "settings"


func _mover_com_setas(rows: int, up: bool, down: bool) -> void:
	var selecao: int = _estado.ui_selection
	if up:
		selecao = (selecao + rows - 1) % rows
	if down:
		selecao = (selecao + 1) % rows
	_estado.ui_selection = clampi(selecao, 0, rows - 1)


## Mouse sobre o botao i: passar por cima seleciona; clicar aciona. Nas linhas de ajuste de
## OPCOES, clicar na metade esquerda diminui e na direita aumenta (sem acionar).
func _mouse_no_botao(i: int, r: Dictionary, mouse: Vector2, mouse_moved: bool, clique: bool,
		pedido: Dictionary) -> void:
	var dentro: bool = mouse.x >= r["x1"] and mouse.x <= r["x2"] \
		and mouse.y >= r["y1"] and mouse.y <= r["y2"]
	if not dentro:
		return
	if mouse_moved or clique:
		_estado.ui_selection = i
	if not clique:
		return
	pedido["action"] = i
	if r.has("tecla"):
		_espera.tecla_coluna = 0 if mouse.x < X_SEGUNDA_COLUNA else 1
	if _ajustando() and i < Configuracoes.SETTINGS_ADJUST_ROWS:
		var esquerda: bool = mouse.x < (r["x1"] + r["x2"]) / 2.0
		pedido["left"] = pedido["left"] or esquerda
		pedido["right"] = pedido["right"] or not esquerda
		pedido["action"] = -1


## Confirmar numa linha de ajuste de OPCOES aumenta; nas outras aciona o botao selecionado.
func _confirmar(pedido: Dictionary) -> void:
	if _ajustando() and _estado.ui_selection < Configuracoes.SETTINGS_ADJUST_ROWS:
		pedido["right"] = true
		return
	pedido["action"] = _estado.ui_selection


## Bipe ao mudar a selecao (nao ao trocar de tela).
func _bipe_se_a_selecao_mudou(rows: int) -> void:
	var estado: String = _estado.game_state
	var selecao: int = _estado.ui_selection
	if estado == _estado_antes and selecao != _selecao_antes and rows > 0:
		_audio.play_sfx("select")
	_estado_antes = estado
	_selecao_antes = selecao


## CONTROLES: esquerda/direita escolhe a coluna da tecla (1a ou 2a).
func _trocar_coluna(pedido: Dictionary) -> void:
	var lados: bool = pedido["left"] or pedido["right"]
	if _estado.game_state != "controls" or not lados:
		return
	if _estado.ui_selection >= MapaTeclas.TECLAS_ACOES.size():
		return
	var coluna := 1 if pedido["right"] else 0
	if _espera.tecla_coluna != coluna:
		_espera.tecla_coluna = coluna
		_audio.play_sfx("select")


func _ajustar(pedido: Dictionary) -> void:
	if pedido["left"] or pedido["right"]:
		_config.ajustar(_estado.ui_selection, 1 if pedido["right"] else -1)
