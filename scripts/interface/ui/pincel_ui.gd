class_name PincelUi
extends RefCounted
## Primitivas de desenho dos menus e do HUD num CanvasItem, sempre em pixels inteiros:
## retangulos no estilo do GameMaker (incluem x2/y2), cantos arredondados em degraus, texto com
## e sem sombra e as pecas do kit de UI (tools/arte/revisao_10_ui.py) em 9-slice esticado.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const KIT := "ui/kit_ui"  # pecas de 9-slice
## peca -> [x, y, largura, altura, margem esquerda, cima, direita, baixo] dentro de kit_ui.png
## (a tabela que tools/arte/revisao_10_ui.py imprime). Botao: a margem de baixo inclui a sombra.
const KIT_PECAS: Dictionary = {
	"painel": [0, 0, 24, 24, 8, 8, 8, 8],
	"botao": [24, 0, 24, 24, 3, 3, 3, 5],
	"botao_sel": [48, 0, 24, 24, 3, 3, 3, 5],
	"botao_peq": [72, 0, 16, 16, 2, 2, 2, 3],
	"botao_peq_sel": [96, 0, 16, 16, 2, 2, 2, 3],
	"placa": [120, 0, 24, 24, 5, 4, 5, 5],
	"trilho": [144, 0, 12, 12, 2, 2, 2, 2],
	"trilho_sel": [168, 0, 12, 12, 2, 2, 2, 2],
	"campo": [192, 0, 12, 12, 2, 2, 2, 2],
	"campo_sel": [216, 0, 12, 12, 2, 2, 2, 2],
	"seg_vazio": [240, 0, 6, 8, 0, 0, 0, 0],
	"seg_cheio": [264, 0, 6, 8, 0, 0, 0, 0],
}

var _ci: CanvasItem


func _init(ci: CanvasItem) -> void:
	_ci = ci


## draw_rectangle(x1, y1, x2, y2, false) do GameMaker: inclui x2/y2.
func retangulo(x1: float, y1: float, x2: float, y2: float, col: Color) -> void:
	_ci.draw_rect(Rect2(x1, y1, x2 - x1 + 1.0, y2 - y1 + 1.0), col, true)


func contorno(x1: float, y1: float, x2: float, y2: float, col: Color) -> void:
	retangulo(x1, y1, x2, y1, col)
	retangulo(x1, y2, x2, y2, col)
	retangulo(x1, y1, x1, y2, col)
	retangulo(x2, y1, x2, y2, col)


## Retangulo de cantos arredondados (em degraus de pixel), incluindo x2/y2.
func arredondado(x1: float, y1: float, x2: float, y2: float, col: Color, r: int = 2) -> void:
	if y2 - y1 < r * 2.0 or x2 - x1 < r * 2.0:
		retangulo(x1, y1, x2, y2, col)
		return
	retangulo(x1, y1 + r, x2, y2 - r, col)
	for i in r:
		var inset := float(r - i)
		retangulo(x1 + inset, y1 + i, x2 - inset, y1 + i, col)
		retangulo(x1 + inset, y2 - i, x2 - inset, y2 - i, col)


## A peca do kit de UI esta gravada? Sem ela, cada parte cai no desenho em codigo (reserva).
func tem_kit() -> bool:
	return Sprites.has_art(KIT)


## Desenha a peca 'peca' de kit_ui.png em 9-slice ocupando (x, y, w, h): cantos 1:1, bordas e
## miolo esticados (as faixas esticadas sao de cor lisa), sempre em pixels inteiros.
func nove_fatias(peca: String, x: float, y: float, w: float, h: float) -> void:
	var cortes := NoveFatias.cortar(KIT_PECAS[peca], x, y, w, h)
	var tex := Sprites.art(KIT)
	for celula in 9:  # linha a linha, da esquerda para a direita
		var i := celula % 3
		var j := floori(celula / 3.0)
		var dw: float = cortes.destino_x[i + 1] - cortes.destino_x[i]
		var dh: float = cortes.destino_y[j + 1] - cortes.destino_y[j]
		if dw <= 0.0 or dh <= 0.0:
			continue
		var origem := Rect2(cortes.origem_x[i], cortes.origem_y[j],
			cortes.origem_x[i + 1] - cortes.origem_x[i], cortes.origem_y[j + 1] - cortes.origem_y[j])
		_ci.draw_texture_rect_region(tex, Rect2(cortes.destino_x[i], cortes.destino_y[j], dw, dh), origem)


## Peca do kit sem 9-slice (segmentos da barra de volume), 1:1 com o canto em (x, y).
func peca_kit(peca: String, x: float, y: float) -> void:
	var p: Array = KIT_PECAS[peca]
	_ci.draw_texture_rect_region(Sprites.art(KIT), Rect2(floorf(x), floorf(y), p[2], p[3]),
		Rect2(p[0], p[1], p[2], p[3]))


## ui_text_plain: texto sem sombra. (x, y) = ponto de ancoragem, centrado na vertical.
## Pedido 2026-12-13: os textos de escala 1 dos menus usam a FONTE PEQUENA (a dos botoes do fim
## de fase); os maiores (titulos de escala 2+) continuam na fonte normal ampliada.
func texto_liso(x: float, y: float, s: String, col: Color, halign: int, escala: float = 1.0) -> void:
	if escala == 1.0 and FontePequena.existe():
		FontePequena.desenha(_ci, x, y, s, col, halign)
		return
	PixelFont.draw_plain(_ci, x, y, s, col, halign, escala)


## ui_text: texto com sombra escura (na fonte pequena, 1 px embaixo, como nos botoes).
func texto(x: float, y: float, s: String, col: Color, halign: int, escala: float = 1.0) -> void:
	if escala == 1.0 and FontePequena.existe():
		FontePequena.desenha(_ci, x, y + 1.0, s, PixelFont.SHADOW, halign)
		FontePequena.desenha(_ci, x, y, s, col, halign)
		return
	texto_liso(x + escala, y + escala, s, CoresUi.COL_DARK, halign, escala)
	texto_liso(x, y, s, col, halign, escala)


## Largura (px) de um texto de escala 1 como texto() o desenha.
func largura_do_texto(s: String) -> float:
	return FontePequena.largura(s) if FontePequena.existe() else PixelFont.width(s)


## Texto do HUD na fonte normal com sombra (o contador de flores e avisos durante o jogo
## continuam grandes, para ler jogando).
func texto_fonte_normal(x: float, y: float, s: String, col: Color, halign: int) -> void:
	PixelFont.draw_plain(_ci, x + 1.0, y + 1.0, s, CoresUi.COL_DARK, halign)
	PixelFont.draw_plain(_ci, x, y, s, col, halign)
