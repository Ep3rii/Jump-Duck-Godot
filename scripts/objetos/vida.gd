extends Node2D
## Vida extra: devolve 1 coracao (ate o maximo). Com a vida cheia, fica onde esta.
## Arte: assets/sprites/arte/vida.png (16 quadros de 16x16, tools/arte/revisao_03_itens.py):
## batida dupla crescendo 1 px por quadro e pausa com reflexo, flutuando em pixels inteiros.
## Sem a tira, usa o coracao do HUD (coracao.png) com o pulso antigo como reserva.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const EfeitoScene := preload("res://scenes/efeito.tscn")
const FPS_BATIDA := 16.0
const QUADROS := 16

var _time := 0.0


func _ready() -> void:
	add_to_group("item")
	add_to_group("sombra")


## Origem = ponto no chao embaixo do coracao.
func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 16.0, 12.0, 12.0)


func collect(_player: Node) -> void:
	if Game.partida.player_lives >= Game.partida.max_lives:
		return
	Game.partida.player_lives += 1
	Game.audio.play_sfx("life")
	var fx := EfeitoScene.instantiate()
	fx.position = position + Vector2(0, -10)
	get_parent().add_child(fx)
	queue_free()


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var bob := floorf(sin(_time * 3.0) * 1.5)
	if Sprites.has_art("vida"):
		Sprites.draw_frame(self, "vida", Rect2(-8.0, -18.0 + bob, 16.0, 16.0),
			int(_time * FPS_BATIDA) % QUADROS)
		return
	# reserva: bate como um coracao: duas batidas rapidas e uma pausa
	var beat := fposmod(_time, 1.2)
	var pulse := 1.0 + (0.12 if beat < 0.1 or (beat > 0.22 and beat < 0.32) else 0.0)
	var s := 0.5 * pulse
	var lado := 32.0 * s  # 16 px no tamanho normal (s = 0,5), crescendo no pulso
	Sprites.draw_frame(self, "coracao", Rect2(-lado * 0.5, -10.0 + bob - lado * 0.5, lado, lado), 0)
