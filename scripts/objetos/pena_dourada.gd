extends Node2D
## Pena dourada secreta (ideias extras de 2026-12-13): uma por fase, escondida atras de uma
## ParedeFalsa. Pegar grava no save (Game.progresso.penas); com as penas de todas as fases o pato
## ganha o chapeu (ArtePato desenha chapeu_pato.png na cabeca). Ja pega antes: aparece apagada
## (quadriculado) e nao conta de novo.
## Arte: assets/sprites/arte/pena_dourada.png (16 quadros de 16x16 girando, tools/arte/
## revisao_40_ideias.py). Origem = meio da base (no chao).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

const ARTE := "pena_dourada"
const FPS := 12.0
const ALFA_JA_PEGA := 0.4

var _t := 0.0
var _fase := ""


func _ready() -> void:
	add_to_group("item")
	add_to_group("pena_dourada")
	add_to_group("luz")
	var level := get_tree().current_scene
	_fase = String(level.get("level_id")) if level != null and "level_id" in level else ""
	if Game.progresso.tem_pena(_fase):
		material = PixelFx.material_dither()
		modulate.a = ALFA_JA_PEGA


func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 26.0, Color(1.0, 0.95, 0.6), 0.9]]


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 14.0, 12.0, 14.0)


func collect(_player: Node) -> void:
	Particulas.emit(get_tree(), "brilho", position + Vector2(0, -8), 18)
	Game.audio.play_sfx("key")
	var novas := Game.progresso.registrar_pena(_fase)
	var total := Game.progresso.penas.size()
	var textos := ["PENA DOURADA SECRETA! (%d DE %d)" % [total, Game.fases.lista.size()]]
	if novas and Game.progresso.tem_chapeu(Chapeus.EXPLORADOR):
		textos.append("TODAS AS PENAS: O PATO GANHOU UM CHAPÉU!")
	Game.legendas.legendar(textos, 2.6, false)
	queue_free()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if not Sprites.has_art(ARTE):
		return
	var bob := floorf(sin(_t * 3.0) * 1.5)
	Sprites.draw_art(self, ARTE, -8.0, -16.0 + bob, int(_t * FPS) % 16, 16)
