class_name TelaResultadoUi
extends RefCounted
## Tela de fase concluida (VOCE CONSEGUIU!): recorde, estrelas acendendo uma por vez, o pato
## comemorando, tempo, flores e pontos. Os botoes sao desenhados pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const MEDALHA := "ui/medalha"  # 9x9 (tools/arte/revisao_36_icones_fases.py)
const CENTRO_X := 160.0
## Estrela do resultado acendendo (estrela_ganha.png, 16 quadros sem laco), uma por vez.
const ESTRELA_GANHA := "estrela_ganha"
const ESTRELA_FPS := 24.0
const ESTRELA_ATRASO := 350  # ms entre uma estrela e a proxima (e antes da primeira)

var _ci: CanvasItem
var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _partida: Partida


func _init(ci: CanvasItem, pincel: PincelUi, moldura: MolduraMenuUi, partida: Partida) -> void:
	_ci = ci
	_pincel = pincel
	_moldura = moldura
	_partida = partida


## 'inicio_ms' = quando a tela comecou (as estrelas acendem a partir dele).
func desenha(layout: Array, now: int, inicio_ms: int) -> void:
	_moldura.painel(50, 8, 270, 176 if layout.size() > 2 else 170)
	_moldura.titulo(12, "VOCÊ CONSEGUIU!")
	if _partida.level_history.size() <= 0:
		return
	var resultado: Dictionary = _partida.level_history[_partida.level_history.size() - 1]
	if resultado.is_empty():
		return
	var cx := CENTRO_X
	# sem "NOVO RECORDE!" o resto sobe 6 px: nao sobra vao embaixo do titulo e os pontos
	# ficam com folga acima dos botoes (que comecam em y = 120)
	var oy := 0.0
	if _partida.last_result_is_record:
		var blink := (now / 300) % 2 == 0
		_pincel.texto(cx, 45, "NOVO RECORDE!", CoresUi.COL_YELLOW if blink else Color.WHITE, PixelFont.CENTER)
	else:
		oy = -6.0
	var stars := Pontuacao.stars_for(resultado["score"])
	for s in 3:
		_desenha_estrela(s, stars, oy, now - inicio_ms)
	_desenha_patos(oy, now)
	_desenha_pontos(resultado, oy)


## 1:1 (16x16), de 24 em 24 px, centradas em cx, em pixels inteiros (sem pulo por seno): as
## ganhas acendem uma por vez (estrela_ganha) e assentam no ultimo quadro.
func _desenha_estrela(s: int, stars: int, oy: float, desde_inicio_ms: int) -> void:
	var dst := Rect2(floorf(CENTRO_X - 24.0 + s * 24.0 - 8.0), floorf(66.0 + oy - 8.0), 16.0, 16.0)
	if s >= stars or not Sprites.has_art(ESTRELA_GANHA):
		Sprites.draw_frame(_ci, "estrela", dst, 0 if s < stars else 1)
		return
	var t := desde_inicio_ms - ESTRELA_ATRASO * (s + 1)
	if t < 0:
		Sprites.draw_frame(_ci, "estrela", dst, 1)
		return
	Sprites.draw_frame(_ci, ESTRELA_GANHA, dst, mini(15, int(t / 1000.0 * ESTRELA_FPS)))


## O pato comemorando dos dois lados das estrelas (o da direita espelhado no proprio eixo).
func _desenha_patos(oy: float, now: int) -> void:
	if not Sprites.has_art("pato_comemora"):
		return
	var cx := CENTRO_X
	var q := int(now / 1000.0 * 16.0) % 16
	var py := floorf(66.0 + oy - 8.0)
	Sprites.draw_frame(_ci, "pato_comemora", Rect2(cx - 64.0, py, 16.0, 16.0), q)
	_ci.draw_set_transform(TelaJanela.UI_OFS + Vector2(cx + 64.0, 0.0), 0.0, Vector2(-1, 1))
	Sprites.draw_frame(_ci, "pato_comemora", Rect2(0.0, py, 16.0, 16.0), q)
	_ci.draw_set_transform(TelaJanela.UI_OFS)


func _desenha_pontos(resultado: Dictionary, oy: float) -> void:
	var cx := CENTRO_X
	var tempo := "TEMPO: %.1f S   +%d" % [resultado["time_seconds"], resultado["time_points"]]
	_pincel.texto(cx, 86 + oy, tempo, Color.WHITE, PixelFont.CENTER)
	if resultado.get("medalha", false):  # medalha de tempo: terminou ate o tempo-alvo
		var mx := floorf(cx - PixelFont.width(tempo) * 0.5 - 13.0)
		Sprites.draw_frame(_ci, MEDALHA, Rect2(mx, floorf(86.0 + oy - 5.0), 9.0, 9.0))
	_pincel.texto(cx, 97 + oy, "FLORES: %d DE %d   +%d" % [resultado["collectibles"],
		resultado["collectible_total"], resultado["collectible_points"]], Color.WHITE, PixelFont.CENTER)
	# Pontos da fase (0..100); com mais de uma fase jogada, mostra tambem o total do jogo.
	if _partida.level_history.size() > 1:
		_pincel.texto(cx, 108 + oy, "PONTOS: %d DE 100   TOTAL: %d" % [resultado["score"], _partida.total_score],
			CoresUi.COL_YELLOW, PixelFont.CENTER)
	else:
		_pincel.texto(cx, 108 + oy, "PONTOS: %d DE 100" % resultado["score"], CoresUi.COL_YELLOW, PixelFont.CENTER)
