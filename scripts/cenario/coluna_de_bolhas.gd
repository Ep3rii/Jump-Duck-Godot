@tool
class_name ColunaDeBolhas
extends Node2D
## Bolhas de ar subindo do fundo (O Brejo, fase 3, proposta aprovada em 2026-12-21): quem mergulha dentro
## delas recupera o folego sem subir. E o que permite tuneis mais longos que um folego. Quem esta ali ve
## o medidor encher: nao ha placa. Origem = canto INFERIOR esquerdo, 1 bloco de largura.
## Arte: coluna_bolhas.png (tools/arte/revisao_55_brejo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const Z := -470  # na frente da agua e do pato
const AR_POR_QUADRO := 6  # do vazio ao cheio em menos de 1 s
const FOLGA := 6.0  # px de cada lado: basta encostar nelas
const QUADROS := 16
const FPS := 12.0

@export var tiles_h := 4:
	set(v):
		tiles_h = v
		queue_redraw()

var _tempo := 0.0


func _ready() -> void:
	add_to_group("bolhas_de_ar")
	z_as_relative = false
	z_index = Z


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - BLOCO * tiles_h, BLOCO, BLOCO * tiles_h).grow_individual(FOLGA, 0.0, FOLGA, 0.0)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato != null and pato.corpo.swim == "dive" and get_rect().intersects(pato.get_mask()):
		pato.corpo.air = mini(CorpoPato.AIR_MAX, pato.corpo.air + AR_POR_QUADRO)


func _process(delta: float) -> void:
	_tempo += delta
	queue_redraw()


func _draw() -> void:
	var quadro := posmod(int(_tempo * FPS), QUADROS)
	for linha in tiles_h:
		Sprites.draw_art(self, "coluna_bolhas", 0.0, -BLOCO * (linha + 1), quadro, QUADROS)
