@tool
class_name GaiolaPresa
extends Node2D
## Gaiola do Rei com aves dentro (O Topo da Torre, fase 10): a caixa arremessada quebra o cadeado e o bando
## sai. O pato so encosta, nao abre. Aberta, fica aberta. Origem = meio da base.
## Arte: gaiola_presa.png e gaiola_abrindo.png (tools/arte/revisao_59_topo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

const TAMANHO := Vector2(24.0, 32.0)
const QUADROS := 16
const QUADRO_PASSO := 0.25
const QUIQUE := Vector2(-0.3, -1.5)  # como AcertoCaixa: a caixa volta um pouco e cai

## Os bandos que ela prende (recebem set_active).
@export var alvos: Array[NodePath] = []

var aberta := false
var _quadro := 0.0


func _ready() -> void:
	add_to_group("gaiola_presa")


func get_rect() -> Rect2:
	return Rect2(global_position + Vector2(-TAMANHO.x * 0.5, -TAMANHO.y), TAMANHO)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	if aberta:
		_quadro = minf(_quadro + QUADRO_PASSO * 2.0, QUADROS - 1.0)
	else:
		_quadro = fmod(_quadro + QUADRO_PASSO, QUADROS)
		_confere_caixas()
	queue_redraw()


func _confere_caixas() -> void:
	for caixa: Caixa in get_tree().get_nodes_in_group("caixa"):
		if caixa.corpo.state == "thrown" and caixa.get_rect().intersects(get_rect()):
			caixa.corpo.vel = Vector2(caixa.corpo.vel.x * QUIQUE.x, QUIQUE.y)
			abrir()
			return


func abrir() -> void:
	if aberta:
		return
	aberta = true
	_quadro = 0.0
	Game.audio.play_sfx("unlock")
	Game.audio.play_sfx("barril_quebra")
	Particulas.emit(get_tree(), "pena", get_rect().get_center(), 8)
	for caminho in AlvosAcionados.acionar(self, alvos, true):
		push_warning("gaiola %s: alvo '%s' nao existe (esperado um Bando)" % [name, caminho])


func _draw() -> void:
	Sprites.draw_art(self, "gaiola_abrindo" if aberta else "gaiola_presa", -TAMANHO.x * 0.5, -TAMANHO.y,
		int(_quadro), QUADROS)
