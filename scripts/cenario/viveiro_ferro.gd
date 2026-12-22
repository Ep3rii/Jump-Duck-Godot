@tool
class_name ViveiroFerro
extends Node2D
## A casa de ferro das aves do Rei (viveiro real, fase 10), atras do pato: a grade contra o ceu e o teto em
## duas folhas. Destrancado, as folhas correm para os lados e a revoada sai. So desenho.
## Origem = canto de cima, a esquerda. Arte: viveiro_grade.png e viveiro_teto.png (tools/arte/revisao_59_topo.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16.0
const Z := -870  # na frente do ceu, atras dos enfeites
const AVES: Array[String] = ["ave_branca", "ave_azul"]
const QUANTAS_AVES := 40
const VELOCIDADE_DAS_AVES := Vector2(50.0, -42.0)
const DURACAO_DA_REVOADA := 14.0  # s
const PASSO_DO_TETO := 1.5  # px por quadro

@export var tiles_w := 40:
	set(v):
		tiles_w = v
		queue_redraw()
@export var tiles_h := 20:
	set(v):
		tiles_h = v
		queue_redraw()

var aberto := false
var _folha_correu := 0.0  # px
var _tempo := 0.0
var _aves: Node2D


func _ready() -> void:
	z_as_relative = false
	z_index = Z
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	if Engine.is_editor_hint():
		return
	_aves = Node2D.new()  # as aves passam na frente do cenario e do pato
	_aves.z_as_relative = false
	_aves.z_index = -440
	_aves.draw.connect(_desenhar_aves)
	add_child(_aves)


func set_active(on: bool) -> void:
	if not on or aberto:
		return
	aberto = true
	Game.audio.play_sfx("door")
	Game.audio.play_sfx("swoop")


func revoando() -> bool:
	return aberto and _tempo < DURACAO_DA_REVOADA


func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint() or not revoando() or Game.estado.game_state != "playing":
		return
	_tempo += delta
	_folha_correu = minf(_folha_correu + PASSO_DO_TETO, tiles_w * BLOCO * 0.5)
	queue_redraw()
	_aves.queue_redraw()


func _desenhar_aves() -> void:
	if not revoando():
		return
	var ninho := Rect2(BLOCO * 4.0, BLOCO * 2.0, (tiles_w - 8) * BLOCO, (tiles_h - 3) * BLOCO)
	Revoada.desenhar(_aves, AVES, ninho, QUANTAS_AVES, VELOCIDADE_DAS_AVES, _tempo)


func _draw() -> void:
	var grade := Sprites.art("viveiro_grade")
	draw_texture_rect(grade, Rect2(0.0, BLOCO, tiles_w * BLOCO, (tiles_h - 1) * BLOCO), true)
	var correu := int(_folha_correu / BLOCO)
	for i in tiles_w:
		var da_borda := mini(i, tiles_w - 1 - i)
		if da_borda < tiles_w / 2 - correu:
			Sprites.draw_art(self, "viveiro_teto", i * BLOCO, 0.0, 0, 1)
