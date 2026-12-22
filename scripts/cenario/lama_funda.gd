@tool
class_name LamaFunda
extends Node2D
## Lama funda da beira do brejo (O Caminho, fase 2). Decisao do dono (2026-12-21): so atrasa, nunca
## machuca. O pato com o pe nela anda na metade da velocidade e pula mais baixo (AndarPularPato).
## Origem no canto INFERIOR esquerdo da poca de 1 bloco de fundo; a superficie fica 9 px abaixo da
## margem. Desenha na frente do pato, que some ate a cintura. Arte: lama_funda.png.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const ALTURA := 7.0
const QUADROS := 16
const FPS := 6.0
const Z := -480  # na frente do pato (-500), como a agua

@export_range(1, 40) var tiles_w := 6:
	set(v):
		tiles_w = v
		queue_redraw()

var _tempo := 0.0
var _quadro := 0


func _ready() -> void:
	z_as_relative = false
	z_index = Z
	if not Engine.is_editor_hint():
		add_to_group("lama_funda")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - ALTURA, BLOCO * tiles_w, ALTURA)


## A mascara (do pato) esta em alguma lama?
static func em(arvore: SceneTree, mascara: Rect2) -> bool:
	return arvore.get_nodes_in_group("lama_funda").any(
		func(lama: LamaFunda) -> bool: return lama.get_rect().intersects(mascara))


func _process(delta: float) -> void:
	_tempo += delta
	var quadro := int(_tempo * FPS) % QUADROS
	if quadro != _quadro:
		_quadro = quadro
		queue_redraw()


func _draw() -> void:
	for coluna in tiles_w:
		Sprites.draw_art(self, "lama_funda", coluna * BLOCO, -ALTURA, _quadro, QUADROS)
