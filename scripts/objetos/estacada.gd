@tool
class_name Estacada
extends Node2D
## Estacada que fecha o ultimo lago da travessia (Jacare Gigante, fase 4): o pato nao passa por cima, por
## baixo nem a quebra. So a bocada do jacare (EmboscadaJacare) a derruba, em 'golpes' vezes: o pato
## espera no tronco ao lado e sai na hora, o mesmo jeito de vencer a luta. Origem = canto INFERIOR esquerdo.
## Arte: estacada.png (tools/arte/revisao_54_caca.py), 3 estados x (ponta, meio).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const BLOCO := 16.0
const ESTADOS := 3
const Z := -470  # na frente da agua

@export var tiles_w := 1
@export var tiles_h := 8:
	set(v):
		tiles_h = v
		queue_redraw()
@export var golpes := 2

var _levou := 0


func _ready() -> void:
	add_to_group("estacada")
	z_as_relative = false
	z_index = Z
	if not Engine.is_editor_hint():
		add_to_group("solid")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - BLOCO * tiles_h, BLOCO * tiles_w, BLOCO * tiles_h)


func caiu() -> bool:
	return _levou >= golpes


func levar_bocada() -> void:
	if caiu():
		return
	_levou += 1
	Game.audio.play_sfx("barril_quebra")
	Particulas.emit(get_tree(), "pedrinha", get_rect().get_center(), 14)
	if caiu():
		remove_from_group("solid")
		visible = false
	queue_redraw()


func _draw() -> void:
	var tira := Sprites.art("estacada")
	var estado := mini(_levou, ESTADOS - 1)
	for linha in tiles_h:
		var parte := 0 if linha == tiles_h - 1 else 1
		for coluna in tiles_w:
			draw_texture_rect_region(tira, Rect2(coluna * BLOCO, -BLOCO * (linha + 1), BLOCO, BLOCO),
				Rect2(estado * BLOCO, parte * BLOCO, BLOCO, BLOCO))
