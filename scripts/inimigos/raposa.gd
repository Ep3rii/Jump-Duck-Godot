extends Enemy
## obj_raposa: inimigo que patrulha ate 64 px para cada lado da posicao inicial.
## Vira antes de bater numa parede ou de cair de uma beirada. Morre com um pisao.
## Arte: assets/sprites/arte/raposa.png (quadros de 23x17: trote 0-15, derrota 16-31 achatando
## e rolando de barriga para cima; tools/arte/revisao_02_inimigos.py), um pouco maior que o
## pato; a mascara de colisao continua do tamanho da do pato.

const Solids := preload("res://scripts/nucleo/solids.gd")

var start_x := 0.0
var patrol_range := 64.0
var walk_speed := 0.5
var dir := -1
var xscale := 1  # image_xscale: 1 = olhando p/ esquerda (como o sprite original)

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := 16  # trote
const QUADRO_W := 23.0  # largura de um quadro da tira (px)
const DERROTA := 16  # derrota 16..31
## Pes da raposa no quadro (px do jogo): a ultima linha (o contorno das patas) fica SOBRE a
## borda do chao, como o pato (ArtePato.ART_ORIGIN); com y = 17 ela parecia flutuar 1 px.
const PIVO := Vector2(12, 16)

var _t := 0.0


func _enemy_ready() -> void:
	add_to_group("raposa")
	effect_offset = Vector2(0, -8)
	particula_derrota = "pelo"
	start_x = position.x
	dir = 1 if xscale < 0 else -1


## Mascara de colisao: do tamanho da do pato (16x14), em pe no chao.
func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 8.0, roundf(position.y) - 14.0, 16.0, 14.0)


## Parede logo a frente, ou (estando no chao) buraco logo a frente.
func _blocked_ahead() -> bool:
	var snap := Solids.snapshot(get_tree())
	var x := roundf(position.x)
	var y := roundf(position.y)
	# Parede: coluna de 1 px logo depois da borda da mascara (8 px para o lado em que olha).
	var wall_x := x - 9.0 if dir < 0 else x + 8.0
	if Solids.hits(snap, Rect2(wall_x, y - 14.0, 1.0, 13.0)):
		return true
	# Beirada: chao logo a frente das patas (6 px).
	var grounded := Solids.hits(snap, Rect2(x, y + 1.0, 1.0, 1.0))
	return grounded and not Solids.hits(snap, Rect2(x + dir * 6.0, y + 1.0, 1.0, 1.0))


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return

	if _blocked_ahead():
		dir = -dir
	else:
		position.x += dir * walk_speed
	if position.x <= start_x - patrol_range:
		dir = 1
	elif position.x >= start_x + patrol_range:
		dir = -1
	xscale = 1 if dir < 0 else -1
	_t += 1.0
	queue_redraw()


func _quadros_tira() -> int:
	return maxi(1, int(round(Sprites.art("raposa").get_width() / QUADRO_W)))


func derrota_inicio() -> int:
	return DERROTA if _quadros_tira() >= DERROTA + 16 else -1


func _draw() -> void:
	# xscale 1 = olhando para a esquerda (como no original)
	# 16 quadros por ciclo de trote (0,7 s, como antes); derrotada: 16..31
	var q := int(_t * 16.0 / 42.0) % QUADROS
	if derrotado:
		q = DERROTA + derrota_quadro
	Sprites.draw_bicho(self, "raposa", q, _quadros_tira(), PIVO, xscale > 0)
