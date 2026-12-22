@tool
class_name FachoDeSol
extends Node2D
## Luz do dia que entra pelos buracos do teto da toca das raposas (O Caminho, fase 2). Decisao do dono
## (2026-12-21): a toca e clara. So desenho, em quadriculado (nunca meio transparente).
## Origem = canto de CIMA, a esquerda; desce 'tiles_h' blocos. Arte: facho_sol.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const QUADROS := 16
const FPS := 10.0
const Z := -590  # na frente das raposas (-600), atras do pato (-500)

@export_range(1, 20) var tiles_h := 5:
	set(v):
		tiles_h = v
		queue_redraw()

var _tempo := 0.0
var _quadro := 0


func _ready() -> void:
	z_as_relative = false
	z_index = Z


func _process(delta: float) -> void:
	_tempo += delta
	var quadro := int(_tempo * FPS) % QUADROS
	if quadro != _quadro:
		_quadro = quadro
		queue_redraw()


func _draw() -> void:
	for linha in tiles_h:
		Sprites.draw_art(self, "facho_sol", 0.0, linha * BLOCO, _quadro, QUADROS)
