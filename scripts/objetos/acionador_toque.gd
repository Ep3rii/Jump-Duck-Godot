@tool
class_name AcionadorToque
extends Node2D
## Peca que o pato gira ou puxa so de encostar e que avisa os alvos com set_active: o registro das
## comportas do claustro (fase 6) e a alavanca do Salao dos Lustres (fase 5). Encostar de novo, depois de
## se afastar, desfaz (com 'so_liga', nao). Decisao do dono (2026-12-21): o que mudou FICA, nada volta
## sozinho; o desafio e pensar, nao correr.
## Origem = meio da base. Arte: registro.png e alavanca.png (tools/arte/revisao_52_registro.py e
## revisao_53_corredor.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")

const TAMANHO := Vector2(16.0, 24.0)
const FOLGA_PARA_REARMAR := 12.0  # px de lado que o pato se afasta para poder girar de novo (boiando
## em cima dele, o pato desce com a agua e nao pode desfazer sem querer)
const QUADROS := 16
const QUADRO_PASSO := 0.5

@export_enum("registro", "alavanca") var aparencia := "registro":
	set(v):
		aparencia = v
		queue_redraw()
## Ligado uma vez, nao desliga mais (a grade da alavanca nao pode fechar com o pato do outro lado).
@export var so_liga := false
## Nos que recebem set_active(girado).
@export var alvos: Array[NodePath] = []
## Portas (porta.gd) que ele abre para sempre, mesmo que uma placa ainda mande nelas: sem isso, o peso
## saindo da placa trancaria o pato do lado de ca da porta.
@export var abre_de_vez: Array[NodePath] = []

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
	if girado and so_liga:
		return
	if _armado and mascara.intersects(get_rect()):
		_girar()
	elif absf(pato.position.x - global_position.x) > TAMANHO.x + FOLGA_PARA_REARMAR:
		_armado = true


func _girar() -> void:
	_armado = false
	girado = not girado
	Game.audio.play_sfx("unlock")
	for caminho in AlvosAcionados.acionar(self, alvos, girado):
		push_warning("acionador %s: alvo '%s' nao existe (esperado um tanque ou uma comporta)" % [name, caminho])
	if girado:
		_abre_de_vez()


func _abre_de_vez() -> void:
	for caminho in abre_de_vez:
		var porta := get_node_or_null(caminho)
		if porta == null or not porta.has_method("abrir_de_vez"):
			push_warning("acionador %s: '%s' nao e uma porta (esperado um no com porta.gd)" % [name, caminho])
			continue
		porta.abrir_de_vez()


func _draw() -> void:
	Sprites.draw_art(self, aparencia, -TAMANHO.x * 0.5, -TAMANHO.y, int(_quadro), QUADROS)
