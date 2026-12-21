class_name TelaResultadoUi
extends RefCounted
## Tela de fase concluida (VOCE CONSEGUIU!): tempo, flores e pontos contando um a um
## (ContagemResultado), depois as estrelas acendendo e o recorde; o pato comemora do lado. Os botoes sao desenhados pelo MenusUi.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const CENTRO_X := 160.0
## Estrela do resultado acendendo (estrela_ganha.png, 16 quadros sem laco), uma por vez.
const ESTRELA_GANHA := "estrela_ganha"
const ESTRELA_FPS := 24.0

var _ci: CanvasItem
var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _icones: IconesUi
var _partida: Partida


func _init(ci: CanvasItem, pincel: PincelUi, moldura: MolduraMenuUi, icones: IconesUi,
		partida: Partida) -> void:
	_ci = ci
	_pincel = pincel
	_moldura = moldura
	_icones = icones
	_partida = partida


## 'inicio_ms' = quando a tela comecou (as estrelas acendem a partir dele).
func desenha(layout: Array, now: int, inicio_ms: int) -> void:
	_moldura.painel(26, 6, 294, 177)
	_moldura.titulo(12, "VOCÊ CONSEGUIU!")
	if _partida.level_history.size() <= 0:
		return
	var resultado: Dictionary = _partida.level_history[_partida.level_history.size() - 1]
	if resultado.is_empty():
		return
	var cx := CENTRO_X
	var ms := now - inicio_ms
	var stars := Pontuacao.stars_for(resultado["score"])
	var acabou := ContagemResultado.terminou(stars, ms)
	# sem "NOVO RECORDE!" o resto sobe 6 px: nao sobra vao embaixo do titulo e os pontos
	# ficam com folga acima dos botoes (que comecam em y = 120)
	var oy := 0.0
	if not _partida.last_result_is_record:
		oy = -6.0
	elif acabou:
		var blink := (now / 300) % 2 == 0
		_pincel.texto(cx, 45, "NOVO RECORDE!", CoresUi.COL_YELLOW if blink else Color.WHITE, PixelFont.CENTER)
	for s in 3:
		_desenha_estrela(s, stars, oy, ms)
	_desenha_patos(oy, now)
	_desenha_pontos(resultado, oy, ms)
	if acabou:
		_desenha_chapeu_novo(resultado, oy)


## 1:1 (16x16), de 24 em 24 px, centradas em cx, em pixels inteiros (sem pulo por seno): as
## ganhas acendem uma por vez (estrela_ganha) e assentam no ultimo quadro.
func _desenha_estrela(s: int, stars: int, oy: float, desde_inicio_ms: int) -> void:
	var dst := Rect2(floorf(CENTRO_X - 24.0 + s * 24.0 - 8.0), floorf(64.0 + oy - 8.0), 16.0, 16.0)
	if s >= stars or not Sprites.has_art(ESTRELA_GANHA):
		Sprites.draw_frame(_ci, "estrela", dst, 0 if s < stars else 1)
		return
	var t := ContagemResultado.tempo_da_estrela(s, desde_inicio_ms)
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
	var py := floorf(64.0 + oy - 8.0)
	Sprites.draw_frame(_ci, "pato_comemora", Rect2(cx - 64.0, py, 16.0, 16.0), q)
	_ci.draw_set_transform(TelaJanela.UI_OFS + Vector2(cx + 64.0, 0.0), 0.0, Vector2(-1, 1))
	Sprites.draw_frame(_ci, "pato_comemora", Rect2(0.0, py, 16.0, 16.0), q)
	_ci.draw_set_transform(TelaJanela.UI_OFS)


## Tempo, flores e pontos, um de cada vez, com os pontos contando do zero (ContagemResultado).
func _desenha_pontos(resultado: Dictionary, oy: float, ms: int) -> void:
	var cx := CENTRO_X
	if ContagemResultado.linha_visivel(0, ms):
		var tempo := "TEMPO: %.1f S   +%d" % [resultado["time_seconds"],
			ContagemResultado.valor(0, resultado["time_points"], ms)]
		_pincel.texto(cx, 90 + oy, tempo, Color.WHITE, PixelFont.CENTER)
		if resultado.get("medalha", false):  # medalha de tempo: terminou ate o tempo-alvo
			_icones.medalha(cx - _pincel.largura_do_texto(tempo) * 0.5 - 13.0, 90.0 + oy, true)
	if ContagemResultado.linha_visivel(1, ms):
		_pincel.texto(cx, 106 + oy, "FLORES: %d DE %d   +%d" % [resultado["collectibles"],
			resultado["collectible_total"], ContagemResultado.valor(1, resultado["collectible_points"], ms)],
			Color.WHITE, PixelFont.CENTER)
	if ContagemResultado.linha_visivel(2, ms):
		var pontos := "PONTOS: %d DE 100" % ContagemResultado.valor(2, resultado["score"], ms)
		if _partida.level_history.size() > 1:  # com mais de uma fase jogada, tambem o total
			pontos += "   TOTAL: %d" % _partida.total_score
		_pincel.texto(cx, 122 + oy, pontos, CoresUi.COL_YELLOW, PixelFont.CENTER)


## Chapeu ganho com este resultado: avisa no fim da contagem.
func _desenha_chapeu_novo(resultado: Dictionary, oy: float) -> void:
	var dados := Chapeus.dados(resultado.get("chapeu_novo", ""))
	if dados.is_empty():
		return
	_pincel.texto(CENTRO_X, 137 + oy, "GANHOU: %s! VEJA NO ÁLBUM" % dados["nome"], Color.WHITE,
		PixelFont.CENTER)
