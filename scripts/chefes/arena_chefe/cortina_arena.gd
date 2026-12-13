class_name CortinaArena
extends Node2D
## Parede na sobra da tela de uma arena menor que a tela (arena_chefe.gd), enquanto ela esta
## fechada. Cobre a parte de fora do retangulo que a camera presa mostraria no fim do
## fechamento; durante o deslize do fechamento, o que esta alem dessa sobra ainda e o mundo de
## verdade, que vai saindo da tela. A sobra vira parede em pixel art: o bloco de miolo do
## tileset (pedra da torre ou terra da fazenda), preso a grade de 16 px do mundo, com uma linha
## de 1 px no contorno da familia (181425 pedra / 3e2731 terra) encostada na arena.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const CameraScript := preload("res://scripts/nucleo/camera.gd")

## Bloco de miolo (indice 13: coluna 1, linha 3 do atlas de 4x10) dos tilesets.
const TILE_MIOLO := Vector2i(1, 3)
const TILE := 16.0
const TERRA_VARIANTES: Array[int] = [20, 21, 22, 23]  # AutoTileGrama.GRASS_DIRT_VARIANTS (terra com pedrinhas)
const TILESETS: Dictionary = {"torre": "tileset_pedra", "fazenda": "tileset_grama"}
## Cores da reserva, sem o tileset.
const COR_CORTINA := Color("181425")
const COR_TIJOLO := Color("262b44")
const COR_TIJOLO_LUZ := Color("3a4466")
const COR_TERRA := Color("3e2731")
const COR_TERRA_LUZ := Color("733e39")

var _retangulo: Rect2
var _tipo_portao: String
var _sala: SalaAtual


func _init(retangulo: Rect2, tipo_portao: String, sala: SalaAtual) -> void:
	_retangulo = retangulo
	_tipo_portao = tipo_portao
	_sala = sala
	name = "Cortina"
	top_level = true
	z_as_relative = false
	z_index = 4000


## So aparece quando o retangulo e menor que a tela e a arena esta fechada.
func atualizar(arena_fechada: bool) -> void:
	var vis := arena_fechada and (_retangulo.size.x < _sala.view_size.x or _retangulo.size.y < _sala.view_size.y)
	visible = vis
	if vis:
		queue_redraw()


func _draw() -> void:
	var tela := Rect2(_sala.cam_pos, _sala.view_size)
	var v := Rect2(CameraScript.preso(_sala.cam_pos, _retangulo, _sala.view_size), _sala.view_size)
	var r := Rect2(_retangulo.position.round(), _retangulo.size.round())
	for f in _faixas_de_fora(v, r):
		_parede(f.intersection(tela))
	_borda_de_luz(v, r, tela)


## As faixas da vista presa 'v' que ficam fora do retangulo 'r' (esquerda, direita, cima, baixo).
func _faixas_de_fora(v: Rect2, r: Rect2) -> Array[Rect2]:
	var faixas: Array[Rect2] = []
	if v.position.x < r.position.x:
		faixas.append(Rect2(v.position.x, v.position.y, r.position.x - v.position.x, v.size.y))
	if v.end.x > r.end.x:
		faixas.append(Rect2(r.end.x, v.position.y, v.end.x - r.end.x, v.size.y))
	if v.position.y < r.position.y:
		faixas.append(Rect2(r.position.x, v.position.y, r.size.x, r.position.y - v.position.y))
	if v.end.y > r.end.y:
		faixas.append(Rect2(r.position.x, r.end.y, r.size.x, v.end.y - r.end.y))
	return faixas


## Borda de 1 px encostada na arena (so nos lados que tem parede), no contorno da familia.
func _borda_de_luz(v: Rect2, r: Rect2, tela: Rect2) -> void:
	var luz := COR_CORTINA if _tipo_portao == "torre" else COR_TERRA
	if not Sprites.has_art(TILESETS.get(_tipo_portao, "")):
		luz = COR_TIJOLO_LUZ if _tipo_portao == "torre" else COR_TERRA_LUZ
	if v.position.x < r.position.x:
		draw_rect(Rect2(r.position.x - 1, v.position.y, 1, v.size.y).intersection(tela), luz)
	if v.end.x > r.end.x:
		draw_rect(Rect2(r.end.x, v.position.y, 1, v.size.y).intersection(tela), luz)


## Preenche 'f' (mundo) com a parede do tipo da arena, em pixels inteiros.
func _parede(f: Rect2) -> void:
	if not f.has_area():
		return
	f = Rect2(f.position.floor(), f.size.ceil())
	var nome: String = TILESETS.get(_tipo_portao, "")
	if Sprites.has_art(nome):
		_parede_de_blocos(f, Sprites.art(nome))
		return
	draw_rect(f, COR_CORTINA)
	if _tipo_portao == "torre":
		_tijolos_reserva(f)
	else:
		_terra_reserva(f)


## Blocos de miolo do tileset presos a grade de 16 px do mundo (recortados na borda de 'f').
func _parede_de_blocos(f: Rect2, tiles: Texture2D) -> void:
	for ty in range(floori(f.position.y / TILE), ceili(f.end.y / TILE)):
		_fileira_de_blocos(ty, f, tiles)


func _fileira_de_blocos(ty: int, f: Rect2, tiles: Texture2D) -> void:
	for tx in range(floori(f.position.x / TILE), ceili(f.end.x / TILE)):
		var bloco := Rect2(tx * TILE, ty * TILE, TILE, TILE)
		var r := bloco.intersection(f)
		if not r.has_area():
			continue
		var src0 := Vector2(_tile_miolo(tx, ty) * 16)
		draw_texture_rect_region(tiles, r, Rect2(src0 + (r.position - bloco.position), r.size))


## Bloco de miolo (coluna, linha no tileset de 4 colunas) da parede no bloco (tx, ty) do mundo.
## Na pedra o miolo 13 ja tem textura. Na terra o 13 e quase liso: alterna as variantes 20..23
## com o mesmo hash do AutoTileGrama (GRASS_DIRT_VARIANTS), para a sobra da tela nao virar uma faixa
## laranja chapada ao lado do chao do nivel.
func _tile_miolo(tx: int, ty: int) -> Vector2i:
	if _tipo_portao != "fazenda":
		return TILE_MIOLO
	var h2 := absi((tx * 73856093) ^ (ty * 19349663) ^ (7 * 83492791)) % 100
	var idx: int = TERRA_VARIANTES[h2 % 4] if h2 < 22 else 13
	return Vector2i(idx % 4, idx / 4)


## Reserva da torre: tijolos 16x8 em amarracao, junta de 1 px em cima e a esquerda,
## desencontrada por fileira.
func _tijolos_reserva(f: Rect2) -> void:
	var x0 := int(f.position.x)
	var y0 := int(f.position.y)
	var x1 := int(f.end.x)
	var y1 := int(f.end.y)
	for y in range(y0 - posmod(y0, 8), y1, 8):
		var desloca := 8 if posmod(floori(y / 8.0), 2) == 1 else 0
		_risco(Rect2(x0, y, x1 - x0, 1), f, COR_TIJOLO)
		for x in range(x0 - posmod(x0 - desloca, 16), x1, 16):
			_risco(Rect2(x, y + 1, 1, 7), f, COR_TIJOLO)
			_risco(Rect2(x + 1, y + 1, 3, 1), f, COR_TIJOLO_LUZ)


## Reserva da fazenda: terra escura com pedrinhas de 2x1 e pontinhos de 1 px numa grade de 8
## (fixos no mundo).
func _terra_reserva(f: Rect2) -> void:
	var x0 := int(f.position.x)
	var y0 := int(f.position.y)
	for y in range(y0 - posmod(y0, 8), int(f.end.y), 8):
		for x in range(x0 - posmod(x0, 8), int(f.end.x), 8):
			_pedrinha(x, y, f)


func _pedrinha(x: int, y: int, f: Rect2) -> void:
	var h := posmod(x * 73 + y * 151, 17)
	if h < 5:
		_risco(Rect2(x + h, y + posmod(h * 3, 7), 2, 1), f, COR_TERRA)
	elif h == 9:
		_risco(Rect2(x + 3, y + 5, 1, 1), f, COR_TERRA_LUZ)


func _risco(r: Rect2, f: Rect2, cor: Color) -> void:
	var i := r.intersection(f)
	if i.has_area():
		draw_rect(i, cor)
