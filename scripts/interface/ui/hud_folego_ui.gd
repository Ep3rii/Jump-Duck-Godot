class_name HudFolegoUi
extends RefCounted
## Folego do pato embaixo d'agua: 5 bolhas que somem conforme o ar acaba (piscam no fim).
## Bolha da arte (ui/bolha_ar.png, quadros de 8x8): linha 0 balancando (laco), linha 1 o
## estouro; o ultimo quadro do estouro e o anel apagado (bolha gasta). Sem a arte, bolha de 7x7
## desenhada em codigo (reserva).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BOLHA := "ui/bolha_ar"
const BOLHA_FPS := 14.0
const BOLHA_ESTOURO_FPS := 24.0
const BOLHAS := 5

var _ci: CanvasItem
var _pincel: PincelUi
var _partida: Partida
var _ar_antes := BOLHAS
var _ar_estouro: Dictionary = {}  # bolha -> inicio do estouro em ms


func _init(ci: CanvasItem, pincel: PincelUi, partida: Partida) -> void:
	_ci = ci
	_pincel = pincel
	_partida = partida


## Bolhas na linha que comeca em row_y.
func desenha(row_y: float, now: int) -> void:
	var left := ceili(_partida.air_ratio * 5.0 - 0.001)
	var blink := _partida.air_ratio < 0.25 and (now / 150) % 2 == 0
	_atualiza_estouros(left, now)
	var arte := Sprites.has_art(BOLHA)
	for i in BOLHAS:
		# piscando no fim do ar: as cheias alternam com o anel apagado
		var cheia := i < left and not blink
		if arte:
			_bolha_arte(5.0 + i * 10.0, row_y + 1.0, i, cheia, now)
		else:
			_bolha_reserva(6.0 + i * 10.0, row_y + 2.0, cheia)


## Fora d'agua: todas as bolhas voltam cheias, sem estouro pendente.
func reinicia() -> void:
	_ar_antes = BOLHAS
	_ar_estouro.clear()


## Bolha gasta estoura a partir de agora; bolha recuperada esquece o estouro.
func _atualiza_estouros(left: int, now: int) -> void:
	if left < _ar_antes:
		for i in range(left, _ar_antes):
			_ar_estouro[i] = now
	elif left > _ar_antes:
		for i in range(_ar_antes, left):
			_ar_estouro.erase(i)
	_ar_antes = left


## Bolha da arte (8x8) com o canto em (x, y): cheia balanca em laco; ao gastar, toca o estouro
## (16 quadros) a partir de _ar_estouro[i] e fica no anel apagado.
func _bolha_arte(x: float, y: float, i: int, cheia: bool, now: int) -> void:
	var linha := 0
	var q := 0
	if cheia:
		q = (int(now / 1000.0 * BOLHA_FPS) + i * 3) % 16
	else:
		linha = 1
		q = 15
		if _ar_estouro.has(i):
			q = mini(15, int((now - int(_ar_estouro[i])) / 1000.0 * BOLHA_ESTOURO_FPS))
	_ci.draw_texture_rect_region(Sprites.art(BOLHA), Rect2(floorf(x), floorf(y), 8.0, 8.0),
		Rect2(q * 8.0, linha * 8.0, 8.0, 8.0))


## Bolha desenhada em codigo (reserva, 7x7) com o canto em (x, y).
func _bolha_reserva(x: float, y: float, cheia: bool) -> void:
	var edge := CoresUi.COL_BUBBLE_EDGE if cheia else CoresUi.COL_BUBBLE_OFF
	if cheia:
		_pincel.retangulo(x + 1, y + 2, x + 5, y + 4, CoresUi.COL_BUBBLE)
		_pincel.retangulo(x + 2, y + 1, x + 4, y + 5, CoresUi.COL_BUBBLE)
		_pincel.retangulo(x + 2, y + 2, x + 2, y + 2, Color.WHITE)  # brilho
	_pincel.retangulo(x + 2, y, x + 4, y, edge)  # topo
	_pincel.retangulo(x + 2, y + 6, x + 4, y + 6, edge)  # base
	_pincel.retangulo(x, y + 2, x, y + 4, edge)  # esquerda
	_pincel.retangulo(x + 6, y + 2, x + 6, y + 4, edge)  # direita
	for c: Vector2 in [Vector2(1, 1), Vector2(5, 1), Vector2(1, 5), Vector2(5, 5)]:  # cantos
		_pincel.retangulo(x + c.x, y + c.y, x + c.x, y + c.y, edge)
