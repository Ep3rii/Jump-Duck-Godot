class_name ParedeFalsa
extends TileMapLayer
## Parede falsa (pena dourada secreta, ideias extras de 2026-12-13): blocos iguais aos do
## Terreno, SEM colisao (fora do grupo "solid_tiles"), desenhados na frente do pato. Quando o
## pato entra nela, ela desbota em quadriculado (PixelFx.material_dither) e mostra o esconderijo;
## saindo, volta a parecer parede. Os geradores de fase escrevem este no (cena_tscn.py).

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const Z_NA_FRENTE := -470  # na frente do Jogador (-500) e das escadas da frente (-480)
const ALFA_DENTRO := 0.25
const VEL_FADE := 0.08  # por quadro
const LINHAS_SEM_FUNDO := 1000  # (para o auto-tile a ultima linha da sala fica bem abaixo)

var _area := Rect2()


func _ready() -> void:
	# auto-tile proprio (sozinha, sem os vizinhos solidos): vira um pilar com topo e quinas,
	# de grama ou de pedra conforme o tileset da fase
	AutoTileGrama.retile([self] as Array[TileMapLayer], LINHAS_SEM_FUNDO)
	z_as_relative = false
	z_index = Z_NA_FRENTE
	material = PixelFx.material_dither()
	var celulas := get_used_rect()
	var lado := Vector2(tile_set.tile_size) if tile_set != null else Vector2(16, 16)
	_area = Rect2(position + Vector2(celulas.position) * lado, Vector2(celulas.size) * lado)


func _physics_process(_delta: float) -> void:
	var p := get_tree().get_first_node_in_group("player") as Node2D
	var dentro := p != null and _area.grow(2.0).has_point(p.position + Vector2(0, -6))
	modulate.a = move_toward(modulate.a, ALFA_DENTRO if dentro else 1.0, VEL_FADE)


## O retangulo (px do mundo) que a parede cobre.
func area() -> Rect2:
	return _area
