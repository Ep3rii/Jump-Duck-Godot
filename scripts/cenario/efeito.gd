extends Node2D
## obj_efeito: brilho que toca uma vez e se destroi (evento Animation End do GameMaker).
## Arte: assets/sprites/arte/brilho.png (16 quadros de 16x16, tools/arte/revisao_03_itens.py):
## ponto que abre em cruz, vira anel e solta faiscas que caem e somem (0,5 s a 32 fps).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const ANIMS := {"default": ["res://assets/sprites/arte/brilho.png", 16, 32.0, false]}

var sprite: AnimatedSprite2D


func _ready() -> void:
	sprite = Sprites.make_art_sprite(Sprites.art_frames(ANIMS), Vector2(8, 8))
	sprite.name = "Sprite"
	add_child(sprite)
	sprite.animation_finished.connect(queue_free)
	sprite.play("default")
