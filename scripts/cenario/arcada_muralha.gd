@tool
class_name ArcadaMuralha
extends Node2D
## Pilares e arcos que seguram o passeio da muralha sobre o telhado (Vento Forte, fase 8): por entre eles
## se ve o ceu. So desenho, atras do pato. Origem = canto de cima, a esquerda.
## Arte: arcada.png (tools/arte/revisao_57_vento.py): pilar, arco da esquerda e arco da direita.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const LADO := 16.0
const PECAS := 3
const PILAR := 0
const ARCO_ESQUERDA := 1
const ARCO_DIREITA := 2

## Coluna (tiles, a partir da origem) de cada pilar.
@export var pilares := PackedInt32Array():
	set(v):
		pilares = v
		queue_redraw()
@export var tiles_h := 5:
	set(v):
		tiles_h = v
		queue_redraw()


func _draw() -> void:
	for coluna in pilares:
		for linha in tiles_h:
			_peca(PILAR, coluna, linha)
		_peca(ARCO_DIREITA, coluna - 1, 0)
		_peca(ARCO_ESQUERDA, coluna + 1, 0)


func _peca(qual: int, coluna: int, linha: int) -> void:
	Sprites.draw_art(self, "arcada", coluna * LADO, linha * LADO, qual, PECAS)
