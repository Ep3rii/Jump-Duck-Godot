@tool
class_name TelhadoFraco
extends Node2D
## Telhas podres dos telhados do Rei (fase 10): aguentam o pato, mas o mergulho do Rei as fura e abre a
## entrada do sotao. Nao voltam. Origem = canto INFERIOR esquerdo, 1 bloco de altura.
## Arte: telhado_fraco.png (tools/arte/revisao_59_topo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const BLOCO := 16.0
const QUADROS := 16
const PASSO := 0.5  # quadros da arte por quadro de fisica

@export var tiles_w := 3:
	set(v):
		tiles_w = v
		queue_redraw()

var furado := false
var _quadro := 0.0


func _ready() -> void:
	add_to_group("telhado_fraco")
	if not Engine.is_editor_hint():
		add_to_group("solid")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - BLOCO, BLOCO * tiles_w, BLOCO)


func som_do_chao() -> String:
	return "madeira"


func furar() -> void:
	if furado:
		return
	furado = true
	remove_from_group("solid")
	Game.audio.play_sfx("barril_quebra")
	Particulas.emit(get_tree(), "pedrinha", get_rect().get_center(), 18)


func _physics_process(_delta: float) -> void:
	if not furado or _quadro >= QUADROS - 1:
		return
	_quadro = minf(_quadro + PASSO, QUADROS - 1)
	queue_redraw()


func _draw() -> void:
	for i in tiles_w:
		Sprites.draw_art(self, "telhado_fraco", i * BLOCO, -BLOCO, int(_quadro), QUADROS)
