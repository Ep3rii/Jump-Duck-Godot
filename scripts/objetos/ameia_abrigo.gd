@tool
class_name AmeiaAbrigo
extends Node2D
## Ameia da muralha (Vento Forte, fase 8): pedra solida que o pulo simples passa. Atras dela o vento nao
## chega. Origem no canto INFERIOR esquerdo. Arte: cenario/ameia.png (tools/arte/revisao_39_ameia.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const TAMANHO := Vector2(16.0, 24.0)
const SOMBRA_DO_VENTO := 40.0  # px abrigados do lado para onde o vento vai
const DESENHOS := 2


func _ready() -> void:
	if not Engine.is_editor_hint():
		add_to_group("solid")
		add_to_group("abrigo_vento")


func get_rect() -> Rect2:
	return Rect2(global_position - Vector2(0.0, TAMANHO.y), TAMANHO)


## A mascara esta na sombra desta ameia? (sentido do sopro: 1 = direita, -1 = esquerda)
func abriga(mascara: Rect2, sentido: int) -> bool:
	var sombra := get_rect()
	sombra.size.x = SOMBRA_DO_VENTO
	sombra.position.x += TAMANHO.x if sentido > 0 else -SOMBRA_DO_VENTO
	return sombra.intersects(mascara)


func som_do_chao() -> String:
	return "pedra"


func _draw() -> void:
	Sprites.draw_art(self, "cenario/ameia", 0.0, -TAMANHO.y, posmod(int(position.x / TAMANHO.x), DESENHOS), DESENHOS)
