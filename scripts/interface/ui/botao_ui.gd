class_name BotaoUi
extends RefCounted
## Botoes dos menus ("almofadinha" arredondada com sombra embaixo) e a flor-cursor que pula ao
## lado do botao selecionado. 'r' e o retangulo do botao de Game.layout_menus.atual()
## ({"x1", "y1", "x2", "y2", "label", "big"?}).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

var _ci: CanvasItem
var _pincel: PincelUi


func _init(ci: CanvasItem, pincel: PincelUi) -> void:
	_ci = ci
	_pincel = pincel


## Botao: o selecionado fica amarelo e ganha a flor-cursor ao lado.
func desenha(r: Dictionary, selected: bool, now: int) -> void:
	var x1: float = r["x1"]
	var y1: float = r["y1"]
	var x2: float = r["x2"]
	var y2: float = r["y2"]
	var small := y2 - y1 < 13.0
	var drop := 1.0 if small else 2.0
	if _pincel.tem_kit():
		# almofada do kit: contorno 181425, brilho em cima, sombra de 'drop' px embaixo
		var peca := "botao_peq" if small else "botao"
		if selected:
			peca += "_sel"
		_pincel.nove_fatias(peca, x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0 + drop)
	else:
		_desenha_reserva(x1, y1, x2, y2, selected, small)
	if selected:
		_desenha_cursor(x1, y1, y2, now)


## Botao desenhado em codigo (sem o kit gravado).
func _desenha_reserva(x1: float, y1: float, x2: float, y2: float, selected: bool,
		small: bool) -> void:
	var rad := 1 if small else 2
	var drop := 1.0 if small else 2.0
	_pincel.arredondado(x1, y1 + drop, x2, y2 + drop, CoresUi.COL_DARK, rad)  # sombra
	_pincel.arredondado(x1, y1, x2, y2, CoresUi.COL_YELLOW_DARK if selected else CoresUi.COL_DARK, rad)  # borda
	_pincel.arredondado(x1 + 1, y1 + 1, x2 - 1, y2 - 1, CoresUi.COL_YELLOW if selected else CoresUi.COL_MID, rad)
	_pincel.retangulo(x1 + 1 + rad, y1 + 1, x2 - 1 - rad, y1 + 1,
		Color.WHITE if selected else CoresUi.COL_LIGHT)


## Flor-cursor sempre 1:1 (16x16) e em pixels inteiros, a esquerda do botao, pulando.
func _desenha_cursor(x1: float, y1: float, y2: float, now: int) -> void:
	var hop := floorf(absf(sin(now / 180.0)) * 3.0)
	Sprites.draw_frame(_ci, "flor", Rect2(floorf(x1 - 18.0),
		floorf((y1 + y2) / 2.0 - 7.0 - hop), 16.0, 16.0), (now / 50) % 16)


## Altura (centro vertical) do texto de escala 1 dentro do botao 'r': centrado, mas com as
## letras comecando no minimo 5 linhas abaixo da borda de cima (borda, brilho, 2 linhas do
## acento e 1 de folga), para o acento de "PRÓXIMA" ou "MÚSICA" nao invadir a borda. So vale
## para botoes de 14 px ou mais (cabem acento + letra + cedilha); os menores ficam centrados.
func altura_texto(r: Dictionary) -> float:
	var ty: float = (r["y1"] + r["y2"]) / 2.0
	if r["y2"] - r["y1"] < 14:
		return ty
	return maxf(ty, r["y1"] + 8.5)  # topo das letras = floor(y - 3.5)


## Botao com o texto centralizado (fonte grande 1:1 nos botoes marcados com "big").
func desenha_com_texto(r: Dictionary, on: bool, now: int) -> void:
	desenha(r, on, now)
	var big: bool = r.get("big", false)
	var ty: float = (r["y1"] + r["y2"]) / 2.0
	if not big:
		ty = altura_texto(r)
	var tx: float = (r["x1"] + r["x2"] + 1.0) / 2.0
	if big and FonteGrande.existe():
		FonteGrande.desenha(_ci, tx, ty, r["label"],
			FonteGrande.MARROM if on else FonteGrande.BRANCO, PixelFont.CENTER)
		return
	var escala := 2.0 if big else 1.0
	if on:
		_pincel.texto_liso(tx, ty, r["label"], CoresUi.COL_YELLOW_DARK, PixelFont.CENTER, escala)
	else:
		_pincel.texto(tx, ty, r["label"], Color.WHITE, PixelFont.CENTER, escala)
