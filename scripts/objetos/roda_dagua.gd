@tool
class_name RodaDagua
extends RodaRelogio
## Roda d'agua (O Poco Alto, fase 9): os mesmos estrados da roda do relogio, mas parada ate o registro
## abrir a bica em cima dela (set_active). Parada, os estrados seguram o pato do mesmo jeito.
## Arte: roda_dagua.png, bica.png e jorro.png (tools/arte/revisao_58_poco.py).

const JORRO_FPS := 16.0
const JORRO_LARGURA := 8.0
const JORRO_ALTURA := 16.0
const EMBALO := 0.03  # a agua leva meio segundo para embalar a roda, e ela para do mesmo jeito
const BICA_ACIMA := 24.0  # px entre o topo da roda e a bica

var bica_aberta := false
var superficie := INF  # da agua do poco: o jorro acaba nela (AlcanceDaAgua)
var _giro := 0.0  # 0 = parada, 1 = na velocidade cheia
var _tempo := 0.0


func _ready() -> void:
	super()
	add_to_group("bica")


func set_active(on: bool) -> void:
	bica_aberta = on
	Game.audio.play_sfx("splash")


func _process(delta: float) -> void:
	_tempo += delta
	if bica_aberta:
		queue_redraw()


func _passo_do_giro() -> float:
	_giro = move_toward(_giro, 1.0 if bica_aberta else 0.0, EMBALO)
	return _giro


func _arte_da_roda() -> String:
	return "roda_dagua"


func _draw() -> void:
	super()
	var topo := -raio - BICA_ACIMA
	Sprites.draw_art(self, "bica", sentido * JORRO_LARGURA - 8.0, topo - 14.0)
	if not bica_aberta:
		return
	var quadro := posmod(int(_tempo * JORRO_FPS), 16)
	var y := topo
	while y < minf(-raio, superficie - global_position.y):
		Sprites.draw_art(self, "jorro", sentido * JORRO_LARGURA - JORRO_LARGURA * 0.5, y, quadro, 16)
		y += JORRO_ALTURA
