class_name MolduraMenuUi
extends RefCounted
## Painel opaco das telas de menu (nada do cenario aparece atras do texto) e a plaquinha
## amarela do titulo, centrada na grade de 320x180.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const CENTRO_X := 160.0

var _pincel: PincelUi


func _init(pincel: PincelUi) -> void:
	_pincel = pincel


## Painel so com cores da Endesga 32, de (x1, y1) a (x2, y2) inclusive.
func painel(x1: float, y1: float, x2: float, y2: float) -> void:
	if _pincel.tem_kit():
		_pincel.nove_fatias("painel", x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0)
		return
	_pincel.arredondado(x1, y1, x2, y2, CoresUi.COL_HI, 3)
	_pincel.arredondado(x1 + 1, y1 + 1, x2 - 1, y2 - 1, CoresUi.COL_MID, 3)
	_pincel.arredondado(x1 + 2, y1 + 2, x2 - 2, y2 - 2, CoresUi.COL_DARK, 2)


## Titulo da tela: plaquinha amarela arredondada com o topo em y.
func titulo(y: float, texto_titulo: String) -> void:
	var half := PixelFont.width(texto_titulo) / 2.0 + 12.0
	var cx := CENTRO_X
	if _pincel.tem_kit():
		# plaquinha do kit (19 px + 2 de sombra), de 160 - half a 160 + half
		var px1 := floorf(cx - half)
		_pincel.nove_fatias("placa", px1, y + 4, floorf(cx + half) - px1 + 1.0, 21.0)
		_pincel.texto_liso(cx, y + 13, texto_titulo, CoresUi.COL_YELLOW_DARK, PixelFont.CENTER)
		return
	_pincel.arredondado(cx - half, y + 6, cx + half, y + 24, CoresUi.COL_DARK, 3)
	_pincel.arredondado(cx - half, y + 4, cx + half, y + 22, CoresUi.COL_YELLOW_DARK, 3)
	_pincel.arredondado(cx - half + 1, y + 5, cx + half - 1, y + 21, CoresUi.COL_YELLOW, 3)
	_pincel.retangulo(cx - half + 4, y + 5, cx + half - 4, y + 5, Color.WHITE)
	_pincel.texto_liso(cx, y + 13, texto_titulo, CoresUi.COL_YELLOW_DARK, PixelFont.CENTER)
