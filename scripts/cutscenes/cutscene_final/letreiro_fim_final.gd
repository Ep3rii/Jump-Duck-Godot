class_name LetreiroFimCutscene
extends RefCounted
## O "FIM" grande no fim da cutscene final, aparecendo em quadriculado (a camada de cima
## transforma alfa em dither de 1 px); a sombra da fonte e opaca, entao desbota junto.

const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")
const TEXTO := "FIM"
const CENTRO := Vector2(160, 92)
const COR := Color(1, 0.86, 0.3)
const ESCALA := 3.0


static func desenhar(ci: CanvasItem, relogio: RelogioCutscene) -> void:
	if relogio.t <= Roteiro.T_LETREIRO_FIM:
		return
	var alfa := relogio.fase(Roteiro.T_LETREIRO_FIM, Roteiro.T_LETREIRO_FIM_CHEIO)
	if alfa <= 0.01:
		return
	PixelFont.draw_plain(ci, CENTRO.x + ESCALA, CENTRO.y + ESCALA, TEXTO, Color(PixelFont.SHADOW, alfa),
		PixelFont.CENTER, ESCALA)
	PixelFont.draw_plain(ci, CENTRO.x, CENTRO.y, TEXTO, Color(COR, alfa), PixelFont.CENTER, ESCALA)
