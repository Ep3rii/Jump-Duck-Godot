class_name TopoTorreCutscene
extends RefCounted
## O palco da cutscene final: o alto da torre (muro baixo com ameias ao fundo e o piso em lajes)
## e o ninho, ja pintados por degrau de luz (fundo/topo_torre_poente.png, ninho_poente.png). Sem a
## torre pintada, monta com o tileset de pedra das fases nas cores originais.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Roteiro := preload("res://scripts/cutscenes/cutscene_final/roteiro_final.gd")

## Alto da torre pre-pintado: canto de cima/esquerda no mundo.
const TORRE_ORIGEM := Vector2(-32, Roteiro.FLOOR_Y - 32.0)
const NINHO_X := 260.0
const NINHO_ALTURA := 8.0  # ninho de 20x8, apoiado no piso
## Tiles do tileset de pedra (reserva): miolo, capa de cima e topo de coluna.
const TILE_MIOLO := 13
const TILE_CAPA := 5
const TILE_TOPO_COLUNA := 25


static func desenhar(ci: CanvasItem, d: int) -> void:
	_desenhar_torre(ci, d)
	LuzPoente.desenhar_camada(ci, "ninho", NINHO_X, Roteiro.FLOOR_Y - NINHO_ALTURA, d)


static func _desenhar_torre(ci: CanvasItem, d: int) -> void:
	if Sprites.has_art("fundo/topo_torre_poente"):
		LuzPoente.desenhar_camada(ci, "fundo/topo_torre", TORRE_ORIGEM.x, TORRE_ORIGEM.y, d)
		return
	var tiles := Sprites.art("tileset_pedra")
	var chao := Roteiro.FLOOR_Y
	for i in range(-2, 22):
		var x := i * 16.0
		_desenhar_muro(ci, tiles, i, x)
		_bloco_pedra(ci, tiles, TILE_CAPA, x, chao)  # laje do piso
		_bloco_pedra(ci, tiles, TILE_MIOLO, x, chao + 16.0)
		_bloco_pedra(ci, tiles, TILE_MIOLO, x, chao + 32.0)


## Ameia (colunas pares): continua o muro (miolo embaixo) e tem contorno em cima e dos lados, sem
## linha na base (topo de coluna). Vao entre ameias: o muro tem a capa de cima.
static func _desenhar_muro(ci: CanvasItem, tiles: Texture2D, i: int, x: float) -> void:
	var chao := Roteiro.FLOOR_Y
	if posmod(i, 2) == 0:
		_bloco_pedra(ci, tiles, TILE_MIOLO, x, chao - 16.0)
		_bloco_pedra(ci, tiles, TILE_TOPO_COLUNA, x, chao - 32.0)
		return
	_bloco_pedra(ci, tiles, TILE_CAPA, x, chao - 16.0)


static func _bloco_pedra(ci: CanvasItem, tiles: Texture2D, idx: int, x: float, y: float) -> void:
	ci.draw_texture_rect_region(tiles, Rect2(x, y, 16, 16),
		Rect2((idx % 4) * 16.0, (idx / 4) * 16.0, 16, 16), Color.WHITE)
