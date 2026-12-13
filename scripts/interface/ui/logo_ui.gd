class_name LogoUi
extends RefCounted
## Titulo do jogo: o logo 1:1 (ui/logo.png, de tools/arte/revisao_10_ui.py: letras balancando e
## brilho passando, 16 quadros). Sem o logo gravado, letras da fonte em onda (reserva).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const LOGO := "ui/logo"  # 16 quadros de 128x32
const LOGO_TAM := Vector2(128, 32)
const LOGO_FPS := 14.0
const TITULO_RESERVA := "JUMP DUCK"
const ESCALA_RESERVA := 3.0
## Contorno escuro em volta de cada letra da reserva (le bem em cima das nuvens) e sombra embaixo.
const CONTORNO_RESERVA: Array[Vector2] = [Vector2(-1, -1), Vector2(0, -1), Vector2(1, -1),
	Vector2(-1, 0), Vector2(1, 0), Vector2(-1, 1), Vector2(0, 1), Vector2(1, 1), Vector2(0, 2),
	Vector2(1, 2), Vector2(-1, 2), Vector2(0, 3)]

var _ci: CanvasItem
var _pincel: PincelUi


func _init(ci: CanvasItem, pincel: PincelUi) -> void:
	_ci = ci
	_pincel = pincel


static func existe() -> bool:
	return Sprites.has_art(LOGO)


## Logo centrado em (cx, y).
func desenha(cx: float, y: float, now: int) -> void:
	if not existe():
		_desenha_reserva(cx, y, now)
		return
	var q := int(now / 1000.0 * LOGO_FPS) % 16
	_ci.draw_texture_rect_region(Sprites.art(LOGO),
		Rect2(floorf(cx - LOGO_TAM.x / 2.0), floorf(y - 14.0), LOGO_TAM.x, LOGO_TAM.y),
		Rect2(q * LOGO_TAM.x, 0.0, LOGO_TAM.x, LOGO_TAM.y))


func _desenha_reserva(cx: float, y: float, now: int) -> void:
	var sc := ESCALA_RESERVA
	var x := cx - PixelFont.width(TITULO_RESERVA, sc) / 2.0
	for i in TITULO_RESERVA.length():
		var ch := TITULO_RESERVA[i]
		if ch != " ":
			var wave := floorf(sin(now / 260.0 + i * 0.7) * 2.0)
			_letra_com_contorno(ch, x, y + wave, Color.WHITE if i < 4 else CoresUi.COL_YELLOW)
		x += (PixelFont.width(ch, sc) + PixelFont.SPACING * sc)


func _letra_com_contorno(ch: String, x: float, y: float, col: Color) -> void:
	for o: Vector2 in CONTORNO_RESERVA:
		_pincel.texto_liso(x + o.x, y + o.y, ch, CoresUi.COL_DARK, PixelFont.LEFT, ESCALA_RESERVA)
	_pincel.texto_liso(x, y, ch, col, PixelFont.LEFT, ESCALA_RESERVA)
