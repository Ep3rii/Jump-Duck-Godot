class_name PatoCutscene
extends RefCounted
## O pato das cutscenes: o sprite com a arte do jogador (ArtePato.anims: as animacoes do jogo e as
## poses de cutscene cujas tiras existem) e a velocidade das poses sem laco.

const Sprites := preload("res://scripts/nucleo/sprites.gd")


## Sprite do pato correndo, com os pes em 'inicio'.
static func criar_sprite(anims: Dictionary, inicio: Vector2) -> AnimatedSprite2D:
	var sprite := Sprites.make_art_sprite(Sprites.art_frames(anims), ArtePato.ART_ORIGIN)
	sprite.position = inicio
	sprite.play("run")
	return sprite


## Pose sem laco: a tira inteira toca dentro da janela do roteiro (janelas: nome -> segundos),
## nem corta no meio nem fica parada no ultimo quadro. Fora das janelas, velocidade normal.
static func velocidade_na_janela(quadros: SpriteFrames, nome: String, janelas: Dictionary) -> float:
	if not janelas.has(nome) or not quadros.has_animation(nome):
		return 1.0
	var dura := quadros.get_frame_count(nome) / maxf(quadros.get_animation_speed(nome), 0.001)
	return dura / float(janelas[nome])
