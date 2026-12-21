class_name IconesUi
extends RefCounted
## Iconezinhos de 9x9 dos menus (ui/icones_mini.png, tools/arte/revisao_45_premios.py), a medalha
## de tempo e as estrelas pequenas, todos centrados na vertical em 'y'.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "ui/icones_mini"
const MEDALHA := "ui/medalha"
const LADO := 9.0
enum { FLOR, PENA, PENA_FALTA, RELOGIO, CORACAO, INTERROGACAO }
## Premio que ainda falta: a propria peca escurecida.
const COR_FALTA := Color("5a6988")

var _ci: CanvasItem


func _init(ci: CanvasItem) -> void:
	_ci = ci


func desenha(quadro: int, x: float, y: float) -> void:
	if Sprites.has_art(ARTE):
		_ci.draw_texture_rect_region(Sprites.art(ARTE), _caixa(x, y), Rect2(quadro * LADO, 0.0, LADO, LADO))


func medalha(x: float, y: float, ganha: bool) -> void:
	if Sprites.has_art(MEDALHA):
		_ci.draw_texture_rect(Sprites.art(MEDALHA), _caixa(x, y), false, Color.WHITE if ganha else COR_FALTA)


## As 3 estrelas pequenas; devolve onde elas terminam.
func estrelas(x: float, y: float, acesas: int) -> float:
	for s in 3:
		Sprites.draw_frame(_ci, "estrela_mini", _caixa(x + s * 10.0, y), 0 if s < acesas else 1)
	return x + 29.0


static func _caixa(x: float, y: float) -> Rect2:
	return Rect2(floorf(x), floorf(y - 4.0), LADO, LADO)
