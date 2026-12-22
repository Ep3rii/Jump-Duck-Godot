@tool
class_name CaboDaPonte
extends Node2D
## O que sobrou da ponte de cordas (O Caminho, fase 2): dois postes e o cabo esticado entre eles, de onde
## pendem as tabuas que balancam (Lustre com aparencia "ponte"). So desenho: o pato passa na frente.
## Origem = ponta do poste da esquerda, na altura do cabo. Arte: cabo_ponte.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const PECAS := 3
enum Peca { PONTA, MEIO, CABO }
const LINHA_DO_NO := 6.0  # linha da ponta do poste em que a corda esta amarrada

@export_range(2, 60) var vao_tiles := 28:
	set(v):
		vao_tiles = v
		queue_redraw()
## Blocos do cabo ate o chao em que os postes estao fincados.
@export_range(1, 30) var poste_tiles := 9:
	set(v):
		poste_tiles = v
		queue_redraw()


func _draw() -> void:
	for coluna in vao_tiles:
		_peca(coluna * BLOCO, 0.0, Peca.CABO)
	for x: float in [0.0, vao_tiles * BLOCO]:
		_peca(x - BLOCO * 0.5, -LINHA_DO_NO, Peca.PONTA)
		for linha in range(1, poste_tiles):
			_peca(x - BLOCO * 0.5, linha * BLOCO - LINHA_DO_NO, Peca.MEIO)
		_peca(x - BLOCO * 0.5, (poste_tiles - 1) * BLOCO, Peca.MEIO)


func _peca(x: float, y: float, peca: Peca) -> void:
	Sprites.draw_art(self, "cabo_ponte", x, y, peca, PECAS)
