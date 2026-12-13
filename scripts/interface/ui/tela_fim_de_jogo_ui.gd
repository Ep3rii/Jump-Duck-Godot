class_name TelaFimDeJogoUi
extends RefCounted
## Tela de fim de jogo (QUACK!): painel como nas outras telas (o cenario nao aparece atras do
## texto), o titulo balancando, o pato tonto e as flores da partida. Os botoes sao desenhados
## pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0

var _ci: CanvasItem
var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _partida: Partida


func _init(ci: CanvasItem, pincel: PincelUi, moldura: MolduraMenuUi, partida: Partida) -> void:
	_ci = ci
	_pincel = pincel
	_moldura = moldura
	_partida = partida


func desenha(now: int) -> void:
	var cx := CENTRO_X
	_moldura.painel(50, 14, 270, 164)
	_desenha_titulo(now)
	if Sprites.has_art("pato_tonto"):
		# o pato cambaleando, tonto (16 quadros em laco), entre o titulo e o texto
		Sprites.draw_frame(_ci, "pato_tonto", Rect2(cx - 8.0, 58.0, 16.0, 16.0),
			int(now / 1000.0 * 16.0) % 16)
	_pincel.texto(cx, 82, "NÃO FOI DESSA VEZ...", Color.WHITE, PixelFont.CENTER, 1.0)
	_pincel.texto(cx, 98, "FLORES: %d DE %d" % [_partida.current_collectibles, _partida.total_collectibles],
		CoresUi.COL_YELLOW, PixelFont.CENTER)


func _desenha_titulo(now: int) -> void:
	if FonteGrande.existe():
		# fonte grande 1:1; cada letra sobe e desce 1 px inteiro, em onda
		FonteGrande.desenha(_ci, CENTRO_X, 44, "QUACK!", FonteGrande.AMARELO, PixelFont.CENTER,
			func(i: int) -> int: return roundi(sin(now / 160.0 - i * 0.9)))
		return
	var wob := floorf(sin(now / 200.0) * 2.0)
	_pincel.texto(CENTRO_X, 46 + wob, "QUACK!", CoresUi.COL_YELLOW, PixelFont.CENTER, 4.0)
