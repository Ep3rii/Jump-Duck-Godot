@tool
class_name ParedeInterna
extends Node2D
## Parede do fundo de um comodo no meio de uma fase ao ar livre (a casinha e os sotaos do Topo da Torre,
## fase 10): sem ela o ceu apareceria dentro de casa. So desenho. Origem = canto de cima, a esquerda.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const Z := -875
const ARTE := "fundo/parede_corredor"
const PENUMBRA := Color(0.62, 0.6, 0.78)  # sem janela: mais escuro que o terraco

@export var tiles_w := 8:
	set(v):
		tiles_w = v
		queue_redraw()
@export var tiles_h := 4:
	set(v):
		tiles_h = v
		queue_redraw()


func _ready() -> void:
	add_to_group("comodo_fechado")
	z_as_relative = false
	z_index = Z
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED


## O comodo no mundo: os bichinhos do ar livre nao entram (LeituraChaoAmbiente).
func caixa_do_comodo() -> Rect2:
	return Rect2(global_position, Vector2(tiles_w, tiles_h) * BLOCO)


func _draw() -> void:
	draw_texture_rect(Sprites.art(ARTE), Rect2(0.0, 0.0, tiles_w * BLOCO, tiles_h * BLOCO), true, PENUMBRA)
