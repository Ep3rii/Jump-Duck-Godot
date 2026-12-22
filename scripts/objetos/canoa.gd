@tool
class_name Canoa
extends Node2D
## Canoa da aldeia (O Brejo, fase 3). Vai a REMO (decisao do dono, 2026-12-21): o pato em cima dela segura
## para um lado e ela anda para la; soltou, desliza ate parar, e fica onde ele a deixar. Um jacare com a
## cabeca de fora barra o caminho: e esperar ele mergulhar. A proa e a popa seguram o pato la dentro (um
## pulo passa por cima). Origem = linha d'agua, no meio. Arte: canoa.png (tools/arte/revisao_55_brejo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")

const LARGURA := 48.0
const FUNDO := 4.0  # altura do fundo (onde o pato pisa) acima da linha d'agua
const ESPESSURA := 6.0
const BORDA := Vector2(4.0, 8.0)
const VELOCIDADE := 1.6  # px por quadro: pouco mais que o nado (1,5)
const ACELERA := 0.05
const DESLIZA := 0.03
const Z := -474  # na frente da agua (-480) e do pato (-500), atras dos juncos
const QUADROS := 16
const PX_POR_QUADRO := 3.0
const TOPO_NA_ARTE := 14.0

## Ate onde ela vai, em x do mundo (px): as margens do lago.
@export var margens := Vector2.ZERO

var _vel := 0.0
var _remado := 0.0
var _bordas: Array[BordaCanoa] = []


func _ready() -> void:
	z_as_relative = false
	z_index = Z
	if Engine.is_editor_hint():
		return
	add_to_group("solid")
	add_to_group("plataforma")
	for lado: float in [-1.0, 1.0]:
		var borda := BordaCanoa.new(BORDA, Vector2(lado * (LARGURA + BORDA.x) * 0.5, -FUNDO))
		_bordas.append(borda)
		add_child(borda)


func get_rect() -> Rect2:
	return Rect2(global_position.x - LARGURA * 0.5, global_position.y - FUNDO, LARGURA, ESPESSURA)


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var em_cima := PassageirosPlataforma.em_cima(get_tree(), get_rect())
	var remada := _remada(em_cima)
	_vel = move_toward(_vel, remada * VELOCIDADE, ACELERA if remada != 0.0 else DESLIZA)
	if _vel == 0.0:
		return
	var meia := LARGURA * 0.5 + BORDA.x
	var destino := clampf(position.x + _vel, margens.x + meia, margens.y - meia)
	if _barrada(destino):
		_vel = 0.0
		return
	var dx := destino - position.x
	position.x = destino
	_remado += absf(dx)
	for passageiro in em_cima:
		passageiro.carry_by(Vector2(dx, 0.0), self)
	queue_redraw()


## -1, 0 ou 1: para onde o pato a bordo segura.
func _remada(em_cima: Array) -> float:
	for passageiro in em_cima:
		if passageiro is Player:
			return signf(passageiro.corpo.move)
	return 0.0


func _barrada(x: float) -> bool:
	var casco := Rect2(x - LARGURA * 0.5 - BORDA.x, position.y - FUNDO, LARGURA + BORDA.x * 2.0, ESPESSURA)
	if Solids.hits(Solids.snapshot(get_tree()), casco, [self, _bordas[0], _bordas[1]]):
		return true
	for jacare in get_tree().get_nodes_in_group("jacare"):
		var adiante := signf(jacare.position.x - position.x) == signf(_vel)
		if adiante and jacare.state == "surface" and casco.grow_individual(8.0, 4.0, 8.0, 8.0).intersects(jacare.get_mask()):
			return true
	return false


func _draw() -> void:
	var quadro := posmod(int(_remado / PX_POR_QUADRO), QUADROS)
	Sprites.draw_art(self, "canoa", -28.0, -FUNDO - TOPO_NA_ARTE, quadro, QUADROS)
