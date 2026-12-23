class_name SolidoDeTeste
extends Node2D
## Parede ou teto postos por um teste: solido (grupo "solid") num retangulo do mundo.

var retangulo := Rect2()


func get_rect() -> Rect2:
	return retangulo
