extends RefCounted
## Fonte pixel do jogo (assets/sprites/arte/fonte.png, gerada por tools/arte/fonte.py), usada
## pela UI, pelas placas de dica e pela cutscene.
## Uso: const PixelFont := preload("res://scripts/interface/pixel_font.gd")
##
## Maiusculas de 7 px de altura, largura proporcional (1 px entre as letras) e acentos em cima
## da letra inteira. Minusculas sao desenhadas como maiusculas. O ponto (x, y) de quem desenha
## e o centro vertical das letras; acentos sobem 3 px acima e a cedilha/virgula descem 2.
## As outras duas fontes 1:1 ficam em scripts/interface/pixel_font/ (FonteGrande, FontePequena)
## e usam o alinhamento e a busca de letra daqui.

const Meta := preload("res://scripts/interface/fonte_meta.gd")

const LEFT := 0
const CENTER := 1
const RIGHT := 2
const SHADOW := Color("193c3e")  # sombra do texto (Endesga 32)
const SPACING := 1.0  # px entre as letras
const UNKNOWN_W := 3.0  # caractere que a fonte nao tem: so um espaco
const ATLAS := "res://assets/sprites/arte/fonte.png"

static var _tex: Texture2D


## Letra 'c' na tabela [indice no atlas, largura]; minuscula cai na maiuscula; [] se nao houver.
static func glifo_em(tabela: Dictionary, c: String) -> Array:
	var g: Array = tabela.get(c, [])
	if g.is_empty():
		g = tabela.get(c.to_upper(), [])
	return g


## Soma das larguras das letras de 's' com 'espaco' entre elas (letra sem glifo vale 'sem_glifo').
static func largura_glifos(tabela: Dictionary, s: String, sem_glifo: float, espaco: float) -> float:
	var w := 0.0
	for i in s.length():
		var g := glifo_em(tabela, s[i])
		w += (float(g[1]) if not g.is_empty() else sem_glifo) + espaco
	return maxf(0.0, w - espaco)


## Coluna (pixel inteiro) onde a primeira letra comeca para a ancoragem 'halign' em x.
static func inicio_x(x: float, largura: float, halign: int) -> float:
	var left := x
	if halign == CENTER:
		left = x - largura * 0.5
	elif halign == RIGHT:
		left = x - largura
	return floorf(left + 0.5)


static func width(s: String, scale: float = 1.0) -> float:
	return largura_glifos(Meta.GLYPHS, s, UNKNOWN_W, SPACING) * scale


## Texto sem sombra. (x, y) = ponto de ancoragem, centrado na vertical.
static func draw_plain(ci: CanvasItem, x: float, y: float, s: String, col: Color,
		halign: int = LEFT, scale: float = 1.0) -> void:
	if _tex == null:
		_tex = load(ATLAS)
	var left := inicio_x(x, width(s, scale), halign)
	# as letras (7 px) ficam centradas em y; a celula tem Meta.TOP linhas acima para o acento
	var top := floorf(y - 4.0 * scale + 0.5) - Meta.TOP * scale
	var cell_h := float(Meta.CELL.y)
	for i in s.length():
		var g := glifo_em(Meta.GLYPHS, s[i])
		if g.is_empty():
			left += (UNKNOWN_W + SPACING) * scale
			continue
		var gw := float(g[1])
		ci.draw_texture_rect_region(_tex, Rect2(left, top, gw * scale, cell_h * scale),
			Rect2(float(g[0]) * Meta.CELL.x, 0.0, gw, cell_h), col)
		left += (gw + SPACING) * scale


## Texto com sombra escura deslocada em 'scale' pixels.
static func draw(ci: CanvasItem, x: float, y: float, s: String, col: Color,
		halign: int = LEFT, scale: float = 1.0) -> void:
	draw_plain(ci, x + scale, y + scale, s, SHADOW, halign, scale)
	draw_plain(ci, x, y, s, col, halign, scale)
