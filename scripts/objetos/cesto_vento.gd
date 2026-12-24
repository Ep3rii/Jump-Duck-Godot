@tool
class_name CestoVento
extends Node2D
## Cesto de carga pendurado no cabo do vao (Vento Forte, fase 8): so anda quando a rajada sopra e leva
## quem esta em cima. O cabo da a volta nas roldanas, entao o cesto do 'cabo_de_volta' anda contra o
## vento: dois cestos se encontram no meio do vao, e o pato troca de um para o outro na calmaria.
## Origem = meio do topo, no lugar em que ele descansa. Arte: tools/arte/revisao_57_vento.py e
## corda_elo.png (revisao_56_caminho.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LARGURA := 40.0
const ALTURA := 6.0  # espessura solida: o pato pisa na borda trancada
const QUADROS_DE_RAMPA := 10  # curta: ele tem de chegar a ponta dentro de uma rajada
const ELO := 4.0
const FOLGA_DE_PE := 2.0  # px entre o pe do pato e o topo para ele contar como dentro do cesto

## Do descanso ate a outra ponta do caminho (px; negativo = para a esquerda).
@export var curso := 160.0
@export var velocidade := 1.0
@export var cabo_de_volta := false
@export var altura_do_cabo := 64.0
## Rajada para a direita e rajada para a esquerda (vento.gd).
@export var vento_direita: NodePath
@export var vento_esquerda: NodePath

var _marcha: MarchaSuave
var _descanso := Vector2.ZERO
var _andado := 0.0  # px desde o descanso, com sinal
var _quadro := 0.0


func _ready() -> void:
	_descanso = position
	_marcha = MarchaSuave.new(QUADROS_DE_RAMPA, 0.0, curso)
	if Engine.is_editor_hint():
		return
	add_to_group("solid")
	add_to_group("plataforma")
	add_to_group("abrigo_vento")


func get_rect() -> Rect2:
	return Rect2(global_position.x - LARGURA * 0.5, global_position.y, LARGURA, ALTURA)


func som_do_chao() -> String:
	return "madeira"


## Quem viaja no cesto vai com o vento, entao ele nao o empurra para fora.
func abriga(mascara: Rect2, _sentido: int) -> bool:
	var area := get_rect()
	return absf(mascara.end.y - area.position.y) <= FOLGA_DE_PE and mascara.end.x > area.position.x \
		and mascara.position.x < area.end.x


## 1 = sopra para a direita, -1 = para a esquerda, 0 = calmaria.
func sopro() -> int:
	return int(_sopra(vento_direita)) - int(_sopra(vento_esquerda))


func _sopra(caminho: NodePath) -> bool:
	var vento := get_node_or_null(caminho) as AreaVento
	return vento != null and vento.is_blowing()


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var antes := _andado
	_andado = _marcha.passo(_andado, _alvo(), velocidade)
	if _andado == antes:
		return
	_quadro = fposmod(_andado * 0.25, 16.0)
	_desliza(roundf(_descanso.x + _andado) - position.x)
	queue_redraw()


## A ponta para onde a rajada leva; na calmaria, freia onde esta.
func _alvo() -> float:
	var lado := sopro() * (-1 if cabo_de_volta else 1)
	if lado == 0:
		return _andado
	return maxf(curso, 0.0) if lado > 0 else minf(curso, 0.0)


## Contrato de PassageirosPlataforma: a fracao que a colisao em pixel inteiro nao mostra.
func desvio_do_desenho() -> Vector2:
	return Vector2(_descanso.x + _andado - position.x, 0.0)


func _desliza(dx: float) -> void:
	var em_cima := PassageirosPlataforma.em_cima(get_tree(), get_rect())
	position.x += dx
	for passageiro in em_cima:
		passageiro.carry_by(Vector2(dx, 0.0), self)


func _draw() -> void:
	draw_set_transform(Vector2.ZERO if Engine.is_editor_hint() else desvio_do_desenho())
	for lado in [-1.0, 1.0]:
		_desenha_corda(Vector2(lado * (LARGURA * 0.5 - 3.0), 0.0))
	Sprites.draw_art(self, "cesto_vento", -LARGURA * 0.5, -2.0, int(_quadro), 16)


## Corda do canto do cesto ate o gancho no cabo. Os elos sao arredondados em relacao ao cesto: a corda anda junto com ele.
func _desenha_corda(canto: Vector2) -> void:
	var gancho := Vector2(0.0, -altura_do_cabo)
	var elos := int(canto.distance_to(gancho) / ELO)
	for i in elos:
		var centro := canto.lerp(gancho, float(i) / elos).round()
		Sprites.draw_art(self, "corda_elo", centro.x - ELO * 0.5, centro.y - ELO * 0.5, i % 2, 2)
