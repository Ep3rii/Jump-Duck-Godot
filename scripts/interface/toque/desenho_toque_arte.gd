class_name DesenhoToqueArte
extends RefCounted
## Botoes de toque desenhados com a arte (ui/botoes_toque.png, de tools/arte/revisao_10_ui.py),
## 1:1. Linha de cima, quadros de 48x48: direcional solto e os bracos apertados (cima, baixo,
## esquerda, direita), que se desenham POR CIMA do solto. Linha de baixo (y = 48), quadros de
## 32x32: A solto, A apertado, B solto, B apertado, pausa solta, pausa apertada (16x16 no meio
## da celula). Solto aparece em dither (ALFA), apertado fica cheio: so o alfa muda (o material
## de dither do no transforma em pixel cheio ou vazio); a cor da arte nao e tingida.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "ui/botoes_toque"
const ARTE_DPAD := 48.0
const ARTE_BOTAO := 32.0
const ARTE_BRACOS: Dictionary = {"up": 1, "down": 2, "left": 3, "right": 4}
## ponto da celula de 32x32 que fica no centro do botao (o desenho solto tem 1 px de sombra
## embaixo; o apertado ja vem 1 px mais baixo)
const ARTE_BOTAO_CENTRO := Vector2(16, 15)
const ALFA := 0.7  # quanto do botao aparece (dither) solto; apertado fica cheio

var _ci: CanvasItem
var _apertadas: AcoesApertadasToque


func _init(ci: CanvasItem, apertadas: AcoesApertadasToque) -> void:
	_ci = ci
	_apertadas = apertadas


static func existe() -> bool:
	return Sprites.has_art(ARTE)


func desenha() -> void:
	var tex := Sprites.art(ARTE)
	var algum_braco := _apertadas.alguma_apertada(LayoutToque.DIRECOES)
	var d := ARTE_DPAD
	var canto := (LayoutToque.DPAD_C - Vector2(d, d) * 0.5).floor()
	_ci.draw_texture_rect_region(tex, Rect2(canto, Vector2(d, d)), Rect2(0, 0, d, d),
		Color(1, 1, 1, 1.0 if algum_braco else ALFA))
	for acao: String in ARTE_BRACOS:
		if not _apertadas.esta_apertada(acao):
			continue
		_ci.draw_texture_rect_region(tex, Rect2(canto, Vector2(d, d)), Rect2(ARTE_BRACOS[acao] * d, 0, d, d))
	_desenha_botao(LayoutToque.PULO_C, 0, _apertadas.esta_apertada("jump"))
	_desenha_botao(LayoutToque.PEGA_C, 2, _apertadas.esta_apertada("grab"))
	_desenha_botao(LayoutToque.PAUSA.get_center(), 4, _apertadas.esta_apertada("pause"))


## Botao redondo (ou a pausa) da arte com o centro em c; 'quadro' = celula do solto (o
## apertado e a seguinte).
func _desenha_botao(c: Vector2, quadro: int, on: bool) -> void:
	var b := ARTE_BOTAO
	var q := quadro + (1 if on else 0)
	var canto := (c - ARTE_BOTAO_CENTRO).floor()
	_ci.draw_texture_rect_region(Sprites.art(ARTE), Rect2(canto, Vector2(b, b)),
		Rect2(q * b, ARTE_DPAD, b, b), Color(1, 1, 1, 1.0 if on else ALFA))
