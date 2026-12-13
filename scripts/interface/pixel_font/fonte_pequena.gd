class_name FontePequena
extends RefCounted
## Fonte pequena 1:1 (assets/sprites/arte/ui/fonte_pequena.png, de tools/arte/revisao_17_caixa.py):
## maiusculas de 5 px (3 px de largura na maioria), acentos de 2 linhas em cima e cedilha/virgula
## 2 linhas abaixo. E a fonte das caixas de texto (falas, placas, legendas: TextoCaixa).
## Branca no atlas: a cor vem de 'col' (tinge). As larguras ficam em GlifosFontePequena.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const ATLAS := "res://assets/sprites/arte/ui/fonte_pequena.png"
const SEM_GLIFO_W := 2.0  # caractere que a fonte nao tem: so um espaco

static var _tex: Texture2D


## A fonte pequena foi gravada (ui/fonte_pequena.png existe e foi importada)?
static func existe() -> bool:
	return _tex != null or ResourceLoader.exists(ATLAS)


## Largura (px) do texto na fonte pequena.
static func largura(s: String) -> float:
	return PixelFont.largura_glifos(GlifosFontePequena.PEQ_GLYPHS, s, SEM_GLIFO_W,
		GlifosFontePequena.PEQ_SPACING)


## Texto na fonte pequena, sem sombra. (x, y) = ancoragem; y = centro vertical das letras (5 px:
## a linha do meio fica em y). Sempre em pixels inteiros.
static func desenha(ci: CanvasItem, x: float, y: float, s: String, col: Color,
		halign: int = PixelFont.LEFT) -> void:
	if _tex == null:
		_tex = load(ATLAS)
	var left := PixelFont.inicio_x(x, largura(s), halign)
	var top := floorf(y + 0.5) - 2.0 - GlifosFontePequena.PEQ_TOP
	var cw := float(GlifosFontePequena.PEQ_CELL.x)
	var ch := float(GlifosFontePequena.PEQ_CELL.y)
	for i in s.length():
		var g := PixelFont.glifo_em(GlifosFontePequena.PEQ_GLYPHS, s[i])
		if g.is_empty():
			left += SEM_GLIFO_W + GlifosFontePequena.PEQ_SPACING
			continue
		var gw := float(g[1])
		ci.draw_texture_rect_region(_tex, Rect2(left, top, gw, ch),
			Rect2(float(g[0]) * cw, 0.0, gw, ch), col)
		left += gw + GlifosFontePequena.PEQ_SPACING
