class_name SustoCoracaoCutscene
extends RefCounted
## Na camada de cima da cutscene inicial: o "!" amarelo do susto sobre o pato quando a sombra
## passa e o coracao do casal quando a Pata recebe a flor.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_inicial/roteiro_inicial.gd")
const COR_EXCLAMACAO := Color("#fee761")

var _relogio: RelogioCutscene
var _pato: PatoCutsceneInicial
var _pata: PataCutsceneInicial


func _init(relogio: RelogioCutscene, pato: PatoCutsceneInicial, pata: PataCutsceneInicial) -> void:
	_relogio = relogio
	_pato = pato
	_pata = pata


func desenhar(ci: CanvasItem) -> void:
	_desenhar_susto(ci)
	_desenhar_coracao(ci)


## exclamacao.png: surge 0-3, treme 4-11, some 12-15. Sem ela, um "!" da fonte pulando.
func _desenhar_susto(ci: CanvasItem) -> void:
	var t := _relogio.t
	if t <= Roteiro.T_SOMBRA + 0.4 or t >= Roteiro.T_SOMBRA + 2.4:
		return
	var chao_y := Roteiro.FLOOR_Y
	if Sprites.has_art("exclamacao"):
		var e := t - Roteiro.T_SOMBRA - 0.4
		var qe := 4 + int((e - 0.25) * 16.0) % 8
		if e < 0.25:
			qe = int(e * 16.0)
		elif e >= 1.6:
			qe = mini(15, 12 + int((e - 1.6) * 10.0))
		Sprites.draw_art(ci, "exclamacao", floorf(_pato.x()) - 8.0, chao_y - 33.0, qe, 16)
		return
	var pulo := floorf(absf(sin(t * 10.0)) * 2.0)
	var x := _pato.x()
	PixelFont.draw_plain(ci, x + 1.0, chao_y - 26.0 - pulo + 1.0, "!", PixelFont.SHADOW, PixelFont.CENTER, 2.0)
	PixelFont.draw_plain(ci, x, chao_y - 26.0 - pulo, "!", COR_EXCLAMACAO, PixelFont.CENTER, 2.0)


## Sobe entre os dois e some em quadriculado.
func _desenhar_coracao(ci: CanvasItem) -> void:
	var t := _relogio.t
	if t <= Roteiro.T_ENTREGA + 0.9 or t >= Roteiro.T_ENTREGA + 2.9 or not Sprites.has_art("coracao"):
		return
	var sobe := floorf(8.0 * _relogio.fase(Roteiro.T_ENTREGA + 0.9, Roteiro.T_ENTREGA + 2.9))
	var c := Vector2(floorf((_pato.x() + _pata.posicao().x) * 0.5) - 8.0, Roteiro.FLOOR_Y - 34.0 - sobe)
	var alfa := 1.0 - _relogio.fase(Roteiro.T_ENTREGA + 2.3, Roteiro.T_ENTREGA + 2.9)
	ci.draw_texture_rect_region(Sprites.art("coracao"), Rect2(c, Vector2(16, 16)),
		Rect2(0, 0, 16, 16), Color(1, 1, 1, alfa))
