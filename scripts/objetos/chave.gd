@tool
extends Node2D
## Chave (fase4 e fase8.tscn): item que vai para o "bolso" do pato (Game.partida.keys, mostrado no HUD).
## Encostar numa porta trancada (porta.gd com "trancada") gasta 1 chave e abre a porta.
## Origem = ponto no chao embaixo da chave. Arte: assets/sprites/arte/chave.png (16 quadros de
## 16x16, tools/arte/revisao_03_itens.py): a chave de prata girando, com o cintilar nos quadros
## 1-2. O HUD usa o quadro 0 (de frente).

const EfeitoScene := preload("res://scenes/efeito.tscn")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const Sprites := preload("res://scripts/nucleo/sprites.gd")
## Giro desenhado na tira (quadros por segundo).
const FPS_GIRO := 12.0
const QUADROS := 16

var _time := 0.0


func _ready() -> void:
	add_to_group("chave")
	add_to_group("item")
	add_to_group("sombra")
	add_to_group("luz")


## A chave brilha no escuro (luz.gd).
func luzes() -> Array:
	return [[global_position + Vector2(0, -8), 24.0, Color(1.0, 1.0, 0.9), 0.9]]


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 6.0, roundf(position.y) - 14.0, 12.0, 12.0)


func collect(_player: Node) -> void:
	var fx := EfeitoScene.instantiate()
	fx.position = position + Vector2(0, -8)
	get_parent().add_child(fx)
	queue_free()
	Particulas.emit(get_tree(), "brilho", position + Vector2(0, -8), 10)
	Game.partida.keys += 1
	Game.audio.play_sfx("key")


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	# flutua em pixels inteiros; o giro e o brilho vem desenhados na tira (nada de escala)
	var bob := floorf(sin(_time * 3.0) * 1.5)
	draw_key(self, Vector2(0, -8 + bob), int(_time * FPS_GIRO) % QUADROS)


## Desenha a chave (assets/sprites/arte/chave.png, quadros de 16x16) centrada em c; o HUD usa a
## mesma funcao com o quadro 0. Se a tira ainda tiver 1 quadro so, fica sempre no quadro 0.
static func draw_key(ci: CanvasItem, c: Vector2, frame := 0) -> void:
	var n := int(Sprites.art("chave").get_width()) / Sprites.QUADRO
	var q := posmod(frame, n) if n > 1 else 0
	Sprites.draw_frame(ci, "chave", Rect2(c.x - 8.0, c.y - 8.0, 16.0, 16.0), q)
