class_name TremorCamera
extends RefCounted
## Tremor leve da camera nas pancadas dos chefes (pedido 2026-12-21; desliga em OPCOES > JOGO).
## Sempre em pixels inteiros e cada vez mais fraco, para a arte nao borrar. A camera.gd soma o
## deslocamento de passo() a posicao; quem bate chama comecar().

const LADOS: Array[Vector2] = [Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, 1)]
const QUADROS_POR_LADO := 2

## () -> bool: o jogador deixou o tremor ligado? (vazio = ligado)
var permitido: Callable

var _forca := 0.0
var _total := 0
var _faltam := 0


## Treme ate 'px' pixels por 'quadros'. Um tremor mais fraco nao corta um mais forte em curso.
func comecar(px: float, quadros: int) -> void:
	if permitido.is_valid() and not permitido.call():
		return
	if quadros <= 0 or px < _forca_agora():
		return
	_forca = px
	_total = quadros
	_faltam = quadros


func parar() -> void:
	_faltam = 0


func tremendo() -> bool:
	return _faltam > 0


## Deslocamento deste quadro (e gasta um quadro).
func passo() -> Vector2:
	if _faltam <= 0:
		return Vector2.ZERO
	var forca := ceilf(_forca_agora())
	var lado := LADOS[int((_total - _faltam) / float(QUADROS_POR_LADO)) % LADOS.size()]
	_faltam -= 1
	return lado * forca


func _forca_agora() -> float:
	return 0.0 if _faltam <= 0 else _forca * float(_faltam) / _total
