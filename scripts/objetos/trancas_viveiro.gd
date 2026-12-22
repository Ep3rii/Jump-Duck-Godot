@tool
class_name TrancasViveiro
extends Node2D
## As trancas do viveiro real (fase 10): cada alavanca abre uma, em qualquer ordem; com todas abertas,
## avisa os alvos (a grade da saida, o teto e os bandos). Origem = meio da fila de cadeados.
## Arte: fechadura_abrir.png (a mesma da porta trancada).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

const LADO := 16.0
const QUADROS := 16
const PASSO := 0.75

@export var quantas := 3:
	set(v):
		quantas = v
		queue_redraw()
@export var alvos: Array[NodePath] = []

var abertas := 0
var _quadros: Array[float] = []


func _ready() -> void:
	_quadros.resize(quantas)
	_quadros.fill(0.0)


## Uma alavanca (so_liga) girou.
func set_active(on: bool) -> void:
	if not on or abertas >= quantas:
		return
	abertas += 1
	Game.audio.play_sfx("unlock")
	if abertas < quantas:
		return
	Game.audio.play_sfx("complete")
	for caminho in AlvosAcionados.acionar(self, alvos, true):
		push_warning("trancas %s: alvo '%s' nao existe (esperado grade, viveiro ou bando)" % [name, caminho])


func _physics_process(_delta: float) -> void:
	for i in mini(abertas, _quadros.size()):
		if _quadros[i] < QUADROS:
			_quadros[i] += PASSO
			queue_redraw()


func _draw() -> void:
	for i in quantas:
		var quadro := 0 if i >= _quadros.size() else int(_quadros[i])
		if quadro < QUADROS:
			Sprites.draw_art(self, "fechadura_abrir", (i - quantas * 0.5) * LADO, -LADO * 0.5, quadro, QUADROS)
