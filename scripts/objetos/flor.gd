extends Node2D
## obj_flor01: item coletavel. Vale pontos no fim da fase (nao conclui a fase sozinha).

const EfeitoScene := preload("res://scenes/efeito.tscn")

const Sprites := preload("res://scripts/nucleo/sprites.gd")
## A rosa (assets/sprites/arte/flor.png, 16 quadros de 16x16, tools/arte/revisao_03_itens.py):
## cabeca e folhas balancando e a estrelinha de brilho girando em volta, ja desenhada nos quadros
## (le como coletavel). A base do caule fica no pixel (7, 15) de todos os quadros, logo a
## esquerda da origem: a flor fica sempre plantada no chao (as fases so poem flor sobre chao
## firme).
const ART_ANIMS := {"default": ["res://assets/sprites/arte/flor.png", 16, 12.0]}
const ART_ORIGIN := Vector2(8, 15)  # base do caule (a linha 15 fica logo acima do chao)

var sprite: AnimatedSprite2D
var _fase := 0.0


func _ready() -> void:
	add_to_group("flor")
	add_to_group("item")
	add_to_group("sombra")
	sprite = Sprites.make_art_sprite(Sprites.art_frames(ART_ANIMS), ART_ORIGIN)
	sprite.name = "Sprite"
	add_child(sprite)
	sprite.play("default")
	# cada flor comeca num quadro proprio (nao balancam nem brilham todas juntas); a flor fica
	# plantada no chao (pedido do dono: nunca flutuando)
	_fase = fposmod(position.x * 0.071 + position.y * 0.037, TAU)
	sprite.frame = int(_fase / TAU * 16.0) % 16


## Mascara de colisao (6x11 px logo acima da origem: o caule e o botao).
func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 3.0, roundf(position.y) - 11.0, 6.0, 11.0)


func collect(_player: Node) -> void:
	if not Game.partida.coletas.registrar(self, "flor"):
		return
	var fx := EfeitoScene.instantiate()
	fx.position = Vector2(position.x, position.y - 6.0)
	get_parent().add_child(fx)
	queue_free()
	Game.audio.play_sfx("flower")
	Game.partida.collect_flower()
