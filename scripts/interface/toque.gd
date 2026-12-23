class_name ControlesToque
extends Node2D
## Controles de toque na tela (celular/tablet), desenhados em pixel art na tela de 384x216.
## - direcional (canto inferior esquerdo): left / right / up / down, com diagonais; o dedo que
##   comecou no direcional continua nele mesmo que escorregue para fora;
## - botao de pulo (A, canto inferior direito) e botao de pegar/arremessar (B);
## - pausa (em cima, no meio).
## Os botoes so apertam as acoes do InputMap (Input.action_press), entao o jogo nao sabe se veio
## do teclado, do controle ou do toque. Os menus ja funcionam tocando: o toque vira clique do
## mouse (emulate_mouse_from_touch, padrao do Godot) e game.gd trata o clique.
## Aparecem so jogando (game_state "playing"); somem quando chega tecla ou controle e voltam no
## proximo toque. Na cutscene, tocar em qualquer lugar passa a fala (acao jump, a mesma do ESPACO).
## Transparencia em pixel: modulate.a com o material de dither (pixel cheio ou vazio).
##
## Este no e a borda com o autoload Game e com a entrada; as partes ficam em
## scripts/interface/toque/ (LayoutToque, DedosToque, AcoesApertadasToque e os dois desenhos).

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

## Quadros em que os dedos que chegam depois do primeiro contam como o mesmo toque (0,15 s): dois dedos
## quase juntos passavam duas falas.
const MESMO_TOQUE := 9

## Liga os controles mesmo sem tela de toque (testes, ou rodar com --toque no PC).
var forcar := false
## O jogador esta usando toque agora (some quando aperta tecla ou controle).
var usando_toque := false
var dedos := DedosToque.new()
var apertadas := AcoesApertadasToque.new()

var _desenho_arte: DesenhoToqueArte
var _desenho_reserva: DesenhoToqueReserva
var _quadros_ate_soltar := 0  # o voltar do Android e o toque da cutscene
var _quadros_do_mesmo_toque := 0
var _visivel_antes := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	material = PixelFx.material_dither()
	_desenho_arte = DesenhoToqueArte.new(self, apertadas)
	_desenho_reserva = DesenhoToqueReserva.new(self, apertadas)
	forcar = "--toque" in OS.get_cmdline_user_args() or "--toque" in OS.get_cmdline_args()
	usando_toque = disponivel()
	# Voltar do Android pausa (ou volta um menu) em vez de fechar o jogo.
	get_tree().quit_on_go_back = false


## O aparelho tem tela de toque (ou foi forcado)?
func disponivel() -> bool:
	return forcar or OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()


func ativo() -> bool:
	return usando_toque and disponivel() and Game.estado.in_level and not Game.estado.transitioning \
		and Game.estado.game_state == "playing"


## Solta todos os dedos e todas as acoes (o jogo pausou ou trocou de tela).
func soltar_tudo() -> void:
	dedos.limpar()
	apertadas.soltar_todas()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		apertadas.apertar("pause")
		_quadros_ate_soltar = 2


func _input(event: InputEvent) -> void:
	if event is InputEventKey or event is InputEventJoypadButton \
			or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.5):
		if usando_toque and not (event is InputEventKey and _tecla_debug(event)):
			usando_toque = false
		return
	if not (event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	if not disponivel():
		return
	usando_toque = true
	var ev := make_input_local(event)
	if Game.estado.game_state == "cutscene":
		_passar_fala(ev)
		return
	if not ativo():
		return
	if not _ler_dedo(ev):
		return
	apertadas.sincronizar(dedos.acoes_desejadas())
	queue_redraw()
	get_viewport().set_input_as_handled()


func _tecla_debug(ev: InputEventKey) -> bool:
	return ev.physical_keycode >= KEY_F1 and ev.physical_keycode <= KEY_F12


## Na cutscene, tocar em qualquer lugar passa a fala da vez.
func _passar_fala(ev: InputEvent) -> void:
	if not ev is InputEventScreenTouch or not ev.pressed or _quadros_do_mesmo_toque > 0:
		return
	apertadas.apertar("jump")
	_quadros_ate_soltar = 2
	_quadros_do_mesmo_toque = MESMO_TOQUE


## Registra o dedo do evento; false = dedo novo fora dos controles (nada muda).
func _ler_dedo(ev: InputEvent) -> bool:
	var indice: int = ev.index
	if ev is InputEventScreenDrag:
		dedos.arrastar(indice, ev.position)
		return true
	if ev.pressed:
		return dedos.tocar(indice, ev.position)
	dedos.levantar(indice)
	return true


func _physics_process(_delta: float) -> void:
	_quadros_do_mesmo_toque = maxi(0, _quadros_do_mesmo_toque - 1)
	_contar_soltura()
	var vis := ativo()
	if vis != _visivel_antes:
		_visivel_antes = vis
		if not vis:
			# saiu do jogo (pausou, morreu, trocou de fase): nada fica preso apertado
			soltar_tudo()
		queue_redraw()
	visible = vis


## O voltar do Android e o toque da cutscene apertam pause/jump por 2 quadros de fisica.
func _contar_soltura() -> void:
	if _quadros_ate_soltar <= 0:
		return
	_quadros_ate_soltar -= 1
	if _quadros_ate_soltar != 0:
		return
	for acao: String in ["pause", "jump"]:
		if apertadas.esta_apertada(acao) and not dedos.acoes_desejadas().has(acao):
			apertadas.soltar(acao)


func _draw() -> void:
	if not ativo():
		return
	if DesenhoToqueArte.existe():
		_desenho_arte.desenha()
		return
	_desenho_reserva.desenha()
