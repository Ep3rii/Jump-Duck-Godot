@tool
class_name RegistroAgua
extends Node2D
## Registro das comportas do claustro (Sala do Trono, fase 6): encostou, o volante gira e os alvos
## (tanques e comportas) recebem set_active; encostar de novo, depois de se afastar, desfaz. Decisao do
## dono (2026-12-21): o nivel novo FICA, nao volta sozinho; o desafio e pensar, nao correr.
## Origem = meio da base. Arte: registro.png (tools/arte/revisao_52_registro.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

const TAMANHO := Vector2(16.0, 24.0)
const FOLGA_PARA_REARMAR := 12.0  # px de lado que o pato se afasta para poder girar de novo (boiando
## em cima dele, o pato desce com a agua e nao pode desfazer sem querer)
const QUADROS := 16
const QUADRO_PASSO := 0.5

## Nos que recebem set_active(girado).
@export var alvos: Array[NodePath] = []

var girado := false
var _armado := true
var _quadro := 0.0


func get_rect() -> Rect2:
	return Rect2(global_position + Vector2(-TAMANHO.x * 0.5, -TAMANHO.y), TAMANHO)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	_confere_pato()
	var alvo := QUADROS - 1.0 if girado else 0.0
	if _quadro != alvo:
		_quadro = move_toward(_quadro, alvo, QUADRO_PASSO)
		queue_redraw()


func _confere_pato() -> void:
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null or pato.corpo.player_state != "alive":
		return
	var mascara := pato.get_mask()
	if _armado and mascara.intersects(get_rect()):
		_girar()
	elif absf(pato.position.x - global_position.x) > TAMANHO.x + FOLGA_PARA_REARMAR:
		_armado = true


func _girar() -> void:
	_armado = false
	girado = not girado
	Game.audio.play_sfx("unlock")
	for caminho in AlvosAcionados.acionar(self, alvos, girado):
		push_warning("registro %s: alvo '%s' nao existe (esperado um tanque ou uma comporta)" % [name, caminho])


func _draw() -> void:
	Sprites.draw_art(self, "registro", -TAMANHO.x * 0.5, -TAMANHO.y, int(_quadro), QUADROS)
