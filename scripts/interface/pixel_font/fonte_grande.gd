class_name FonteGrande
extends RefCounted
## Fonte grande 1:1 (assets/sprites/arte/fonte_grande.png, de tools/arte/revisao_10_ui.py):
## letras de 10 px ja coloridas, com contorno 181425 e sombra embaixo, para titulos (QUACK!,
## botao grande). Uma linha do atlas por cor (BRANCO, AMARELO, MARROM); desenhar sempre com
## Color.WHITE (nada de tingir). As larguras ficam em GlifosFonteGrande.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const BRANCO := 0
const AMARELO := 1
const MARROM := 2  # texto do botao selecionado (amarelo): sem contorno, sombra amarela
const ATLAS := "res://assets/sprites/arte/fonte_grande.png"

static var _tex: Texture2D


## A fonte grande foi gravada (fonte_grande.png existe)?
static func existe() -> bool:
	return _tex != null or ResourceLoader.exists(ATLAS)


## Largura (px) do texto na fonte grande, so as letras (o contorno passa 1 px de cada lado).
static func largura(s: String) -> float:
	return PixelFont.largura_glifos(GlifosFonteGrande.BIG_GLYPHS, s, PixelFont.UNKNOWN_W,
		GlifosFonteGrande.BIG_SPACING)


## Texto na fonte grande 1:1. (x, y) = ancoragem, y = centro vertical das letras (10 px).
## 'variante' = BRANCO, AMARELO ou MARROM. 'onda' (opcional) = deslocamento vertical inteiro
## por letra (Callable(i) -> int), para o titulo balancar sem escalar nada.
static func desenha(ci: CanvasItem, x: float, y: float, s: String, variante: int = BRANCO,
		halign: int = PixelFont.LEFT, onda: Callable = Callable()) -> void:
	if _tex == null:
		_tex = load(ATLAS)
	var left := PixelFont.inicio_x(x, largura(s), halign)
	var top := floorf(y - GlifosFonteGrande.BIG_ALT * 0.5 + 0.5) - GlifosFonteGrande.BIG_TOP
	var cw := float(GlifosFonteGrande.BIG_CELL.x)
	var ch := float(GlifosFonteGrande.BIG_CELL.y)
	for i in s.length():
		var g := PixelFont.glifo_em(GlifosFonteGrande.BIG_GLYPHS, s[i])
		if g.is_empty():
			left += PixelFont.UNKNOWN_W + GlifosFonteGrande.BIG_SPACING
			continue
		var gw := float(g[1])
		var dy := 0.0
		if onda.is_valid():
			dy = float(onda.call(i))
		# a celula comeca 1 px antes da letra (contorno) e tem +2 de contorno/sombra a direita
		ci.draw_texture_rect_region(_tex, Rect2(left - 1.0, top + dy, gw + 3.0, ch),
			Rect2(float(g[0]) * cw, variante * ch, gw + 3.0, ch))
		left += gw + GlifosFonteGrande.BIG_SPACING
