class_name DicaPularCutscene
extends RefCounted
## "ENTER: PULAR" no canto de baixo/direita da tela. Sobre as lajes claras do piso da cena final o
## texto sumia, entao vai numa faixa escura (#181425, Endesga 32) encostada no canto, em branco
## opaco. A faixa e opaca (a camada de cima transforma alfa em quadriculado).

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const TEXTO := "ENTER: PULAR"
const FUNDO := Color("#181425")
const APARECE_EM := 1.0  # s: nao cobre a abertura da cena


## canto: canto de baixo/direita da tela, no mundo.
static func desenhar(ci: CanvasItem, canto: Vector2, t: float) -> void:
	if t <= APARECE_EM:
		return
	var x := canto.x - 4.0
	var w := PixelFont.width(TEXTO)
	ci.draw_rect(Rect2(floorf(x - w - 3.0), canto.y - 12.0, w + 7.0, 12.0), FUNDO)
	PixelFont.draw_plain(ci, x, canto.y - 6.0, TEXTO, Color.WHITE, PixelFont.RIGHT)
