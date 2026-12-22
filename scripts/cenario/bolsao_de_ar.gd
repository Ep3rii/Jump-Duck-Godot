@tool
class_name BolsaoDeAr
extends Node2D
## Ar preso num vao do teto quando a agua sobe (O Poco Alto, fase 9): quem sobe ali de cabeca respira. No
## seco nao aparece: e so um nicho no teto. Origem = canto superior esquerdo do vao, que tem 1 bloco de
## altura: o teto segura o pato com a cabeca para fora d'agua.
## Arte: bolsao_ar.png (tools/arte/revisao_58_poco.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const ALTURA_DO_AR := 10.0
const Z := -979  # na frente do corpo da agua (Z_FUNDO de agua.gd), atras do pato
const QUADROS := 16
const FPS := 10.0
const DESVIO_ENTRE_BLOCOS := 5

@export var tiles_w := 3:
	set(v):
		tiles_w = v
		queue_redraw()

var _tempo := 0.0


func _ready() -> void:
	add_to_group("bolsao_de_ar")
	z_as_relative = false
	z_index = Z
	visible = Engine.is_editor_hint()


func get_rect() -> Rect2:
	return Rect2(global_position, Vector2(BLOCO * tiles_w, ALTURA_DO_AR))


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	visible = _coberto()
	if visible:
		ArDebaixoDagua.encher(get_tree().get_first_node_in_group("player") as Player, get_rect())


## A agua ja passou do teto do vao?
func _coberto() -> bool:
	for agua: AguaFase in get_tree().get_nodes_in_group("agua"):
		if agua.get_rect().has_point(global_position + Vector2(1.0, 1.0)):
			return true
	return false


func _process(delta: float) -> void:
	_tempo += delta
	queue_redraw()


func _draw() -> void:
	for i in tiles_w:
		var quadro := posmod(int(_tempo * FPS) + i * DESVIO_ENTRE_BLOCOS, QUADROS)
		Sprites.draw_art(self, "bolsao_ar", i * BLOCO, 0.0, quadro, QUADROS)
