@tool
class_name RaizesDaToca
extends Node2D
## Raizes penduradas no teto da toca das raposas (O Caminho, fase 2). So desenho.
## Cada ponto de 'pontas' e o canto de cima, a esquerda, de um tufo. Arte: raizes_toca.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const DESENHOS := 3

@export var pontas := PackedVector2Array():
	set(v):
		pontas = v
		queue_redraw()


func _draw() -> void:
	for i in pontas.size():
		Sprites.draw_art(self, "raizes_toca", pontas[i].x, pontas[i].y, i % DESENHOS, DESENHOS)
