extends RefCounted
## Fonte pixel do jogo (assets/sprites/arte/fonte.png, gerada por tools/arte/fonte.py), usada
## pela UI, pelas placas de dica e pela cutscene.
## Uso: const PixelFont := preload("res://scripts/interface/pixel_font.gd")
##
## Maiusculas de 7 px de altura, largura proporcional (1 px entre as letras) e acentos em cima
## da letra inteira. Minusculas sao desenhadas como maiusculas. O ponto (x, y) de quem desenha
## e o centro vertical das letras; acentos sobem 3 px acima e a cedilha/virgula descem 2.

const Meta := preload("res://scripts/interface/fonte_meta.gd")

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


## Fonte pequena 1:1 (assets/sprites/arte/ui/fonte_pequena.png, de tools/arte/revisao_17_caixa.py):
## maiusculas de 5 px (3 px de largura na maioria), acentos de 2 linhas em cima e cedilha/virgula
## 2 linhas abaixo. E a fonte das caixas de texto (falas, placas, legendas: caixa_texto.gd).
## Branca no atlas: a cor vem de 'col' (tinge). As larguras ficam no bloco FONTE PEQUENA no fim.
const PEQ_ATLAS := "res://assets/sprites/arte/ui/fonte_pequena.png"
static var _tex_peq: Texture2D


## A fonte pequena foi gravada (ui/fonte_pequena.png existe e foi importada)?
static func has_peq() -> bool:
	return _tex_peq != null or ResourceLoader.exists(PEQ_ATLAS)


static func _peq_glyph(c: String) -> Array:
	var g: Array = PEQ_GLYPHS.get(c, [])
	if g.is_empty():
		g = PEQ_GLYPHS.get(c.to_upper(), [])
	return g


## Largura (px) do texto na fonte pequena.
static func width_peq(s: String) -> float:
	var w := 0.0
	for i in s.length():
		var g := _peq_glyph(s[i])
		w += (float(g[1]) if not g.is_empty() else 2.0) + PEQ_SPACING
	return maxf(0.0, w - PEQ_SPACING)


## Texto na fonte pequena, sem sombra. (x, y) = ancoragem; y = centro vertical das letras (5 px:
## a linha do meio fica em y). Sempre em pixels inteiros.
static func draw_peq(ci: CanvasItem, x: float, y: float, s: String, col: Color,
		halign: int = LEFT) -> void:
	if _tex_peq == null:
		_tex_peq = load(PEQ_ATLAS)
	var left := x
	if halign == CENTER:
		left = x - width_peq(s) * 0.5
	elif halign == RIGHT:
		left = x - width_peq(s)
	left = floorf(left + 0.5)
	var top := floorf(y + 0.5) - 2.0 - PEQ_TOP
	var cw := float(PEQ_CELL.x)
	var ch := float(PEQ_CELL.y)
	for i in s.length():
		var g := _peq_glyph(s[i])
		if g.is_empty():
			left += 2.0 + PEQ_SPACING
			continue
		var gw := float(g[1])
		ci.draw_texture_rect_region(_tex_peq, Rect2(left, top, gw, ch),
			Rect2(float(g[0]) * cw, 0.0, gw, ch), col)
		left += gw + PEQ_SPACING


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


# BEGIN FONTE PEQUENA (gerado por tools/arte/revisao_17_caixa.py --salvar; nao editar)
const PEQ_CELL := Vector2i(6, 10)
const PEQ_TOP := 3  # linha da celula onde comeca a letra (5 px de altura)
const PEQ_ALT := 5
const PEQ_SPACING := 1.0
## letra: [indice no atlas ui/fonte_pequena.png, largura em px]
const PEQ_GLYPHS := {
	"A": [0, 3],
	"B": [1, 3],
	"C": [2, 3],
	"D": [3, 3],
	"E": [4, 3],
	"F": [5, 3],
	"G": [6, 3],
	"H": [7, 3],
	"I": [8, 3],
	"J": [9, 3],
	"K": [10, 3],
	"L": [11, 3],
	"M": [12, 5],
	"N": [13, 4],
	"O": [14, 3],
	"P": [15, 3],
	"Q": [16, 3],
	"R": [17, 3],
	"S": [18, 3],
	"T": [19, 3],
	"U": [20, 3],
	"V": [21, 3],
	"W": [22, 5],
	"X": [23, 3],
	"Y": [24, 3],
	"Z": [25, 3],
	"0": [26, 3],
	"1": [27, 3],
	"2": [28, 3],
	"3": [29, 3],
	"4": [30, 3],
	"5": [31, 3],
	"6": [32, 3],
	"7": [33, 3],
	"8": [34, 3],
	"9": [35, 3],
	" ": [36, 2],
	".": [37, 1],
	",": [38, 1],
	":": [39, 1],
	";": [40, 1],
	"!": [41, 1],
	"?": [42, 3],
	"/": [43, 3],
	"-": [44, 2],
	"+": [45, 3],
	"(": [46, 2],
	")": [47, 2],
	"[": [48, 2],
	"]": [49, 2],
	"<": [50, 3],
	">": [51, 3],
	"%": [52, 3],
	"'": [53, 1],
	"\"": [54, 3],
	"=": [55, 3],
	"*": [56, 3],
	"Á": [57, 3],
	"À": [58, 3],
	"Â": [59, 3],
	"Ã": [60, 3],
	"É": [61, 3],
	"Ê": [62, 3],
	"Í": [63, 3],
	"Ó": [64, 3],
	"Ô": [65, 3],
	"Õ": [66, 3],
	"Ú": [67, 3],
	"Ç": [68, 3],
}
# END FONTE PEQUENA
