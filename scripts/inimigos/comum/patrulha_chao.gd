class_name PatrulhaChao
extends RefCounted
## Patrulha no chao dos inimigos que andam (raposa, cobra): vai e volta ate 'alcance' px de cada
## lado do ponto inicial e vira antes de bater numa parede ou de cair de uma beirada. A mascara
## e a do pato (16x14, em pe no chao).

const Solids := preload("res://scripts/nucleo/solids.gd")

var inicio_x := 0.0
var alcance := 64.0
var velocidade := 0.5
var dir := -1


## inicio: x inicial; olha_esquerda: para onde comeca andando.
func _init(inicio: float, alcance_px: float, vel: float, olha_esquerda: bool) -> void:
	inicio_x = inicio
	alcance = alcance_px
	velocidade = vel
	dir = -1 if olha_esquerda else 1


## Um quadro de patrulha: devolve o x novo (snap: Solids.snapshot da arvore).
func passo(pos: Vector2, snap: Array) -> float:
	var x := pos.x
	if bloqueado_a_frente(pos, snap):
		dir = -dir
	else:
		x += dir * velocidade
	if x <= inicio_x - alcance:
		dir = 1
	elif x >= inicio_x + alcance:
		dir = -1
	return x


## Parede logo a frente, ou (estando no chao) buraco logo a frente.
func bloqueado_a_frente(pos: Vector2, snap: Array) -> bool:
	var x := roundf(pos.x)
	var y := roundf(pos.y)
	# Parede: coluna de 1 px logo depois da borda da mascara (8 px para o lado em que olha).
	var wall_x := x - 9.0 if dir < 0 else x + 8.0
	if Solids.hits(snap, Rect2(wall_x, y - 14.0, 1.0, 13.0)):
		return true
	# Beirada: chao logo a frente das patas (6 px).
	var no_chao := Solids.hits(snap, Rect2(x, y + 1.0, 1.0, 1.0))
	return no_chao and not Solids.hits(snap, Rect2(x + dir * 6.0, y + 1.0, 1.0, 1.0))
