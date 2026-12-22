@tool
class_name TelhadoTorre
extends Node2D
## Telhas na borda dos telhados da torre (Vento Forte, fase 8), por cima da pedra solida: quem cai da
## muralha ou do cesto para ali. So desenho. Origem = canto de cima, a esquerda. Arte: telhado.png
## (tools/arte/revisao_57_vento.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LADO := 16.0
const DESENHOS := 3

@export var tiles_w := 4:
	set(v):
		tiles_w = v
		queue_redraw()


func _draw() -> void:
	for i in tiles_w:
		Sprites.draw_art(self, "telhado", i * LADO, 0.0, posmod(i * 7, DESENHOS), DESENHOS)
