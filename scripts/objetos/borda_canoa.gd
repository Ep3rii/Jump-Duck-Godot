class_name BordaCanoa
extends Node2D
## Proa ou popa da Canoa: um batente solido baixo, que anda com ela e segura o pato la dentro.

var _tamanho: Vector2


func _init(tamanho: Vector2, pe: Vector2) -> void:
	_tamanho = tamanho
	position = pe


func _ready() -> void:
	add_to_group("solid")


func get_rect() -> Rect2:
	return Rect2(global_position.x - _tamanho.x * 0.5, global_position.y - _tamanho.y, _tamanho.x, _tamanho.y)
