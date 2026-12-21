@tool
class_name LancadorBarris
extends Node2D
## De onde os barris da adega saem rolando (fase 6). De tempos em tempos toca o aviso (barril_aviso:
## dois toques de madeira e o ronco comecando) e o barril treme no lugar; AVISO quadros depois ele
## sai rolando para 'sentido'. So funciona com o pato perto (nao enche a fase de barris nem de som).
## Origem = pe do barril que vai sair.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const BARRIL := preload("res://scenes/barril_rolando.tscn")

const AVISO := 50  # quadros entre o aviso e o barril sair (o som dura ~0,85 s)
const TREMOR := 1.0

## Quadros entre um barril e o seguinte.
@export var intervalo := 210
## Quadros antes do primeiro (lancadores vizinhos fora de compasso).
@export var atraso_inicial := 0
@export_enum("esquerda:-1", "direita:1") var sentido := 1
## Distancia (px, na horizontal) do pato ate o lancador para ele funcionar.
@export var alcance := 480.0
## O mesmo na vertical: pequeno, so funciona com o pato no andar dele.
@export var alcance_vertical := 10000.0
## Paredes em que o barril vira de lado antes de quebrar (andares em ziguezague).
@export var viradas := 0

var _quadros := 0


func _ready() -> void:
	_quadros = -atraso_inicial


## O barril treme e o aviso ja tocou: ele sai rolando daqui a pouco.
func avisando() -> bool:
	return _quadros > 0 and _ate_sair() <= AVISO


func _ate_sair() -> int:
	return intervalo - posmod(_quadros, intervalo)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing" or not _pato_perto():
		return
	_quadros += 1
	if _quadros <= 0:  # o primeiro sai 'intervalo' quadros depois do atraso, sempre com aviso
		return
	if _ate_sair() == AVISO:
		Game.audio.play_sfx("barril_aviso")
	if posmod(_quadros, intervalo) == 0:
		_lanca()
	queue_redraw()


func _pato_perto() -> bool:
	var pato := get_tree().get_first_node_in_group("player") as Node2D
	if pato == null:
		return false
	var distancia := (pato.global_position - global_position).abs()
	return distancia.x < alcance and distancia.y < alcance_vertical


func _lanca() -> void:
	var barril: BarrilRolando = BARRIL.instantiate()
	barril.sentido = sentido
	barril.viradas = viradas
	barril.position = position
	get_parent().add_child(barril)


func _draw() -> void:
	if not Engine.is_editor_hint() and not avisando():
		return
	var tremor := 0.0
	if not Engine.is_editor_hint():
		tremor = TREMOR if posmod(_quadros, 4) < 2 else -TREMOR
	Sprites.draw_art(self, "barril_rolando", -8.0 + tremor, -15.0, 0, 16)
