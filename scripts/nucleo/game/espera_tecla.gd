class_name EsperaTecla
extends RefCounted
## CONTROLES: espera a tecla nova de uma acao. A tecla apertada vira a escolhida; ESC, ENTER,
## botao do controle, clique ou toque cancelam. Nos quadros logo depois, o menu ignora a tecla
## (senao a tecla nova tambem valia como comando do menu).

## Resultado de processar_evento: o evento nao e desta espera / foi engolido / foi tratado (o
## Game marca o evento como tratado no viewport).
enum Resultado { IGNORADO, ENGOLIDO, TRATADO }

## Quadros de fisica em que o menu ignora a tecla que acabou de chegar.
const QUADROS_DE_FOLGA := 2
const BOTOES_QUE_CANCELAM: Array[MouseButton] = [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT,
	MOUSE_BUTTON_MIDDLE]

## Acao esperando a tecla nova ("" = nenhuma) e qual das 2 colunas (0 ou 1).
var tecla_esperando: String = ""
var tecla_coluna: int = 0
var _ignorar_ate_quadro := -1

var _definir_tecla: Callable  # (acao: String, coluna: int, tecla: int) -> void
var _tocar_sfx: Callable  # (nome: String) -> void


func _init(definir_tecla: Callable, tocar_sfx: Callable) -> void:
	_definir_tecla = definir_tecla
	_tocar_sfx = tocar_sfx


func esperando() -> bool:
	return not tecla_esperando.is_empty()


## Esperando a tecla nova ou ela acabou de chegar: o menu nao reage neste quadro.
func bloqueando_menu(quadro: int) -> bool:
	return esperando() or quadro <= _ignorar_ate_quadro


## Quadro de fisica do Game: o voltar (ESC, ou o do Android: toque.gd aperta a acao pause, sem
## evento) cancela a espera. Devolve true se o menu nao deve reagir neste quadro.
func prende_o_menu(quadro: int, apertou_voltar: bool) -> bool:
	if esperando() and apertou_voltar:
		cancelar(quadro)
	return bloqueando_menu(quadro)


## Desiste de esperar a tecla nova (bipe de negado); o menu ignora os quadros seguintes.
func cancelar(quadro: int) -> void:
	_tocar_sfx.call("denied")
	tecla_esperando = ""
	_ignorar_ate_quadro = quadro + QUADROS_DE_FOLGA


func processar_evento(event: InputEvent, quadro: int) -> Resultado:
	if not esperando():
		return Resultado.IGNORADO
	if _cancela_a_espera(event):
		cancelar(quadro)
		return Resultado.TRATADO
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return Resultado.ENGOLIDO if event is InputEventKey else Resultado.IGNORADO
	var code := int(key.physical_keycode)
	if MapaTeclas.tecla_reservada(code):
		cancelar(quadro)  # ESC, ENTER: nao viram tecla escolhida
		return Resultado.TRATADO
	_definir_tecla.call(tecla_esperando, tecla_coluna, code)
	_tocar_sfx.call("confirm")
	tecla_esperando = ""
	_ignorar_ate_quadro = quadro + QUADROS_DE_FOLGA
	return Resultado.TRATADO


## Botao do controle, clique (menos a rodinha) ou toque na tela cancelam a espera, como o ESC.
static func _cancela_a_espera(event: InputEvent) -> bool:
	if event is InputEventJoypadButton or event is InputEventScreenTouch:
		return event.is_pressed()
	var mb := event as InputEventMouseButton
	return mb != null and mb.pressed and mb.button_index in BOTOES_QUE_CANCELAM
