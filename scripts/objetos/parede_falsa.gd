class_name ParedeFalsa
extends Node2D
## Parede falsa (pena dourada secreta, ideias extras de 2026-12-13): um nicho escondido numa
## parede que ja existe. Depois que a fase monta e auto-tila as camadas solidas, este no TIRA delas
## as celulas do retangulo 'celulas' e as desenha ele mesmo (mesmo tileset, mesmo desenho), na
## frente do pato e sem colisao: por fora a parede fica identica; quando o pato entra, ela desbota
## em quadriculado (PixelFx.material_dither) e mostra a pena. Os geradores de fase escrevem este no
## (gerar_partes/esconderijo.py, pena_secreta.py).

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")
const Z_NA_FRENTE := -470  # na frente do Jogador (-500) e das escadas da frente (-480)
const ALFA_DENTRO := 0.25
const VEL_FADE := 0.08  # por quadro
const BLOCO := 16

## Celulas da parede (coordenadas de tile) que viram falsas.
@export var celulas := Rect2i(0, 0, 2, 2)

var _area := Rect2()


func _ready() -> void:
	z_as_relative = false
	z_index = Z_NA_FRENTE
	material = PixelFx.material_dither()
	_area = Rect2(Vector2(celulas.position * BLOCO), Vector2(celulas.size * BLOCO))
	_tomar_celulas.call_deferred()  # depois do auto-tile do level.gd (que roda no _ready dele)


func _physics_process(_delta: float) -> void:
	var p := get_tree().get_first_node_in_group("player") as Node2D
	var dentro := p != null and _area.grow(2.0).has_point(p.position + Vector2(0, -6))
	modulate.a = move_toward(modulate.a, ALFA_DENTRO if dentro else 1.0, VEL_FADE)


## O retangulo (px do mundo) que a parede cobre.
func area() -> Rect2:
	return _area


## Copia as celulas de cada camada solida para uma camada propria (filha, sem colisao) e as apaga
## da camada solida.
func _tomar_celulas() -> void:
	for camada: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		var minhas := camada.get_used_cells().filter(func(c: Vector2i) -> bool: return celulas.has_point(c))
		if minhas.is_empty():
			continue
		var copia := TileMapLayer.new()
		copia.tile_set = camada.tile_set
		copia.position = camada.position
		copia.use_parent_material = true  # desbota junto (quadriculado do no pai)
		for c in minhas:
			copia.set_cell(c, camada.get_cell_source_id(c), camada.get_cell_atlas_coords(c),
				camada.get_cell_alternative_tile(c))
			camada.erase_cell(c)
		add_child(copia)
