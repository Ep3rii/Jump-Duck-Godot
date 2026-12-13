class_name CameraArena
extends RefCounted
## Prende e solta a camera (SalaAtual.camera_limit, camera.gd) no retangulo da arena de chefe.
## Fechando, a camera desliza para dentro (fechar_quadros, pixels inteiros); soltando, volta a
## seguir o pato com uma transicao suave (ou um corte seco, quadros = 1).

var _sala: SalaAtual
## So a identidade da arena: vai para sala.arena_chefe (quem prende a camera agora).
var _arena: Node
var _retangulo: Rect2
var _fechar_quadros: int


func _init(sala: SalaAtual, arena: Node, retangulo: Rect2, fechar_quadros: int) -> void:
	_sala = sala
	_arena = arena
	_retangulo = retangulo
	_fechar_quadros = fechar_quadros


func prender() -> void:
	_sala.camera_fechar_quadros = maxi(1, _fechar_quadros)
	_sala.camera_limit = _retangulo
	_sala.arena_chefe = _arena


func soltar(quadros: int) -> void:
	_sala.camera_soltar_quadros = quadros
	_sala.camera_limit = Rect2()
	if _sala.arena_chefe == _arena:
		_sala.arena_chefe = null
