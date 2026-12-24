@tool
class_name RodaRelogio
extends Node2D
## Roda da casa do relogio (Escadaria, fase 7, proposta aprovada em 2026-12-21): gira devagar e leva
## estrados sempre na horizontal. O pato embarca embaixo e sai no alto. So plataforma, de mao unica: o
## estrado so segura quem vem de cima (o de cima nao bate na cabeca de quem pula do de baixo) e passa
## por quem esta no caminho, sem prensar.
## Origem = centro da roda. Arte: relogio_*.png (tools/arte/revisao_51_escadaria.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LARGURA_ESTRADO := 32.0
const QUADROS := 16
const ANGULO_DA_TIRA := TAU / 6.0  # a roda tem seis raios: a tira cobre de um ao seguinte
const RAIO_GRANDE := 60.0  # daqui para cima usa a roda grande

## Do centro ao topo de cada estrado (px).
@export var raio := 72.0
@export var estrados := 4
## Quadros de fisica por volta.
@export var periodo := 480
## 1 = sentido do relogio (sobe pela esquerda); -1 = ao contrario.
@export_enum("horario:1", "anti-horario:-1") var sentido := 1

var _quadros := 0.0
var _tabuas: Array[PlataformaConduzida] = []


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	for i in estrados:
		var tabua := PlataformaConduzida.new(LARGURA_ESTRADO, "relogio_estrado", lugar_do_estrado(i, 0))
		_tabuas.append(tabua)
		add_child(tabua)


func estrado(qual: int) -> PlataformaConduzida:
	return _tabuas[qual]


## Lugar do estrado, relativo ao centro, daqui a 'adiante' quadros.
func lugar_do_estrado(qual: int, adiante: int) -> Vector2:
	return _lugar_exato(qual, adiante).round()


func _lugar_exato(qual: int, adiante: int) -> Vector2:
	return Vector2.from_angle(_angulo(adiante) + TAU * qual / estrados) * raio


func _angulo(adiante: int) -> float:
	return TAU * sentido * (_quadros + adiante) / maxi(periodo, 1)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	_quadros += _passo_do_giro()
	var pato := get_tree().get_first_node_in_group("player") as Player
	for i in _tabuas.size():
		var destino := _lugar_exato(i, 0)
		_tabuas[i].deixar_solida(_por_cima(pato, _tabuas[i]) and _tabuas[i].livre_em(destino))
		_tabuas[i].mover_para(destino)
	queue_redraw()


## Quanto a roda anda neste quadro (a roda d'agua para sem a bica).
func _passo_do_giro() -> float:
	return 1.0


func _arte_da_roda() -> String:
	return "relogio_roda" if raio >= RAIO_GRANDE else "relogio_roda_pequena"


## O pe do pato esta no topo do estrado ou acima dele?
func _por_cima(pato: Player, tabua: PlataformaConduzida) -> bool:
	return pato == null or pato.position.y <= tabua.global_position.y + 1.0


func _draw() -> void:
	var arte := _arte_da_roda()
	var lado := Sprites.art_size(arte, QUADROS).x
	var quadro := posmod(floori(_angulo(0) / ANGULO_DA_TIRA * QUADROS), QUADROS)
	Sprites.draw_art(self, arte, -lado * 0.5, -lado * 0.5, quadro, QUADROS)
