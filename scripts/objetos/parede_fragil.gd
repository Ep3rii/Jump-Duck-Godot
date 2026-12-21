@tool
class_name ParedeFragil
extends Node2D
## Parede rachada da adega (fase 6): solida ate um barril rolando bater nela; ai ela desmorona
## (parede_fragil.png, 16 quadros) e deixa de ser solida para sempre. E o jeito de achar a pena sem
## placa explicando (proposta aprovada em 2026-12-21). O pato nao a quebra.
## Origem no canto INFERIOR esquerdo, 1 bloco de largura e 'tiles_h' de altura.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const QUADROS := 16
const PASSO := 0.5  # quadros da arte por quadro de fisica (~0,5 s desmoronando)

@export var tiles_h := 2:
	set(v):
		tiles_h = v
		queue_redraw()

var quebrada := false
var _quadro := 0.0


func _ready() -> void:
	add_to_group("parede_fragil")
	if not Engine.is_editor_hint():
		add_to_group("solid")


func get_rect() -> Rect2:
	return Rect2(global_position.x, global_position.y - 16.0 * tiles_h, 16.0, 16.0 * tiles_h)


func quebrar() -> void:
	if quebrada:
		return
	quebrada = true
	remove_from_group("solid")
	Game.audio.play_sfx("crack")
	Particulas.emit(get_tree(), "pedrinha", get_rect().get_center(), 14)


func _physics_process(_delta: float) -> void:
	if not quebrada or _quadro >= QUADROS - 1:
		return
	_quadro = minf(_quadro + PASSO, QUADROS - 1)
	queue_redraw()


func _draw() -> void:
	for linha in tiles_h:
		Sprites.draw_art(self, "parede_fragil", 0.0, -16.0 * (linha + 1), int(_quadro), QUADROS)
