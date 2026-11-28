extends RefCounted
## Fonte pixel do jogo (assets/sprites/arte/fonte.png, gerada por tools/arte/fonte.py), usada
## pela UI, pelas placas de dica e pela cutscene.
## Uso: const PixelFont := preload("res://scripts/pixel_font.gd")
##
## Maiusculas de 7 px de altura, largura proporcional (1 px entre as letras) e acentos em cima
## da letra inteira. Minusculas sao desenhadas como maiusculas. O ponto (x, y) de quem desenha
## e o centro vertical das letras; acentos sobem 3 px acima e a cedilha/virgula descem 2.

const Meta := preload("res://scripts/fonte_meta.gd")

const LEFT := 0
const CENTER := 1
const RIGHT := 2
const SHADOW := Color("193c3e")  # sombra do texto (Endesga 32)
const SPACING := 1.0  # px entre as letras
const UNKNOWN_W := 3.0  # caractere que a fonte nao tem: so um espaco

static var _tex: Texture2D
static var _tex_big: Texture2D

## Fonte grande 1:1 (assets/sprites/arte/fonte_grande.png, de tools/arte/revisao_10_ui.py):
## letras de 10 px ja coloridas, com contorno 181425 e sombra embaixo, para titulos (QUACK!,
## botao grande). Uma linha do atlas por cor (BIG_BRANCO, BIG_AMARELO, BIG_MARROM); desenhar
## sempre com Color.WHITE (nada de tingir). As larguras ficam no bloco FONTE GRANDE no fim.
const BIG_BRANCO := 0
const BIG_AMARELO := 1
const BIG_MARROM := 2  # texto do botao selecionado (amarelo): sem contorno, sombra amarela
const BIG_ATLAS := "res://assets/sprites/arte/fonte_grande.png"


static func _glyph(c: String) -> Array:
	var g: Array = Meta.GLYPHS.get(c, [])
	if g.is_empty():
		g = Meta.GLYPHS.get(c.to_upper(), [])
	return g


static func width(s: String, scale: float = 1.0) -> float:
	var w := 0.0
	for i in s.length():
		var g := _glyph(s[i])
		w += (float(g[1]) if not g.is_empty() else UNKNOWN_W) + SPACING
	return maxf(0.0, w - SPACING) * scale


## Texto sem sombra. (x, y) = ponto de ancoragem, centrado na vertical.
static func draw_plain(ci: CanvasItem, x: float, y: float, s: String, col: Color,
		halign: int = LEFT, scale: float = 1.0) -> void:
	if _tex == null:
		_tex = load("res://assets/sprites/arte/fonte.png")
	var left := x
	if halign == CENTER:
		left = x - width(s, scale) * 0.5
	elif halign == RIGHT:
		left = x - width(s, scale)
	left = floorf(left + 0.5)
	# as letras (7 px) ficam centradas em y; a celula tem Meta.TOP linhas acima para o acento
	var top := floorf(y - 4.0 * scale + 0.5) - Meta.TOP * scale
	var cell_h := float(Meta.CELL.y)
	for i in s.length():
		var g := _glyph(s[i])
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


## A fonte grande foi gravada (fonte_grande.png existe)?
static func has_big() -> bool:
	return _tex_big != null or ResourceLoader.exists(BIG_ATLAS)


static func _big_glyph(c: String) -> Array:
	var g: Array = BIG_GLYPHS.get(c, [])
	if g.is_empty():
		g = BIG_GLYPHS.get(c.to_upper(), [])
	return g


## Largura (px) do texto na fonte grande, so as letras (o contorno passa 1 px de cada lado).
static func width_big(s: String) -> float:
	var w := 0.0
	for i in s.length():
		var g := _big_glyph(s[i])
		w += (float(g[1]) if not g.is_empty() else UNKNOWN_W) + BIG_SPACING
	return maxf(0.0, w - BIG_SPACING)


## Texto na fonte grande 1:1. (x, y) = ancoragem, y = centro vertical das letras (10 px).
## 'variante' = BIG_BRANCO, BIG_AMARELO ou BIG_MARROM. 'onda' (opcional) = deslocamento vertical
## inteiro por letra (Callable(i) -> int), para o titulo balancar sem escalar nada.
static func draw_big(ci: CanvasItem, x: float, y: float, s: String, variante: int = BIG_BRANCO,
		halign: int = LEFT, onda: Callable = Callable()) -> void:
	if _tex_big == null:
		_tex_big = load(BIG_ATLAS)
	var left := x
	if halign == CENTER:
		left = x - width_big(s) * 0.5
	elif halign == RIGHT:
		left = x - width_big(s)
	left = floorf(left + 0.5)
	var top := floorf(y - BIG_ALT * 0.5 + 0.5) - BIG_TOP
	var cw := float(BIG_CELL.x)
	var ch := float(BIG_CELL.y)
	for i in s.length():
		var g := _big_glyph(s[i])
		if g.is_empty():
			left += UNKNOWN_W + BIG_SPACING
			continue
		var gw := float(g[1])
		var dy := 0.0
		if onda.is_valid():
			dy = float(onda.call(i))
		# a celula comeca 1 px antes da letra (contorno) e tem +2 de contorno/sombra a direita
		ci.draw_texture_rect_region(_tex_big, Rect2(left - 1.0, top + dy, gw + 3.0, ch),
			Rect2(float(g[0]) * cw, variante * ch, gw + 3.0, ch))
		left += gw + BIG_SPACING


# BEGIN FONTE GRANDE (gerado por tools/arte/revisao_10_ui.py --salvar; nao editar)
const BIG_CELL := Vector2i(12, 18)
const BIG_TOP := 4  # linhas da celula acima da letra (contorno + acento + folga)
const BIG_ALT := 10  # altura da letra
const BIG_SPACING := 1.0
## letra: [indice no atlas fonte_grande.png, largura da letra em px (sem contorno)]
const BIG_GLYPHS := {
	"A": [0, 6],
	"B": [1, 6],
	"C": [2, 6],
	"D": [3, 6],
	"E": [4, 6],
	"F": [5, 6],
	"G": [6, 6],
	"H": [7, 6],
	"I": [8, 4],
	"J": [9, 6],
	"K": [10, 6],
	"L": [11, 6],
	"M": [12, 8],
	"N": [13, 6],
	"O": [14, 7],
	"P": [15, 6],
	"Q": [16, 6],
	"R": [17, 6],
	"S": [18, 6],
	"T": [19, 7],
	"U": [20, 6],
	"V": [21, 6],
	"W": [22, 8],
	"X": [23, 6],
	"Y": [24, 6],
	"Z": [25, 6],
	"0": [26, 6],
	"1": [27, 4],
	"2": [28, 6],
	"3": [29, 6],
	"4": [30, 6],
	"5": [31, 6],
	"6": [32, 6],
	"7": [33, 6],
	"8": [34, 6],
	"9": [35, 6],
	" ": [36, 4],
	".": [37, 2],
	",": [38, 2],
	":": [39, 2],
	"!": [40, 2],
	"?": [41, 6],
	"/": [42, 6],
	"-": [43, 4],
	"+": [44, 7],
	"(": [45, 3],
	")": [46, 3],
	"<": [47, 4],
	">": [48, 4],
	"%": [49, 6],
	"'": [50, 2],
	"\"": [51, 6],
	"=": [52, 4],
	"*": [53, 6],
	"Á": [54, 6],
	"À": [55, 6],
	"Â": [56, 6],
	"Ã": [57, 6],
	"É": [58, 6],
	"Ê": [59, 6],
	"Í": [60, 4],
	"Ó": [61, 7],
	"Ô": [62, 7],
	"Õ": [63, 7],
	"Ú": [64, 6],
	"Ç": [65, 6],
}
# END FONTE GRANDE
