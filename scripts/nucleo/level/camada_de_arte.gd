class_name CamadaDeArte
extends RefCounted
## Monta o tile_set de uma camada a partir de uma tira de blocos de 16 px da arte
## (assets/sprites/arte/) e pinta as celulas: tiles gerados em codigo (fase_teste.gd) e o
## enfeite de topo da estrada do fim de fase (level.gd).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const BLOCO := 16
## Sal do hash que escolhe a variacao do enfeite de topo por posicao (sempre a mesma).
const SAL_ENFEITE_TOPO := 3


## Preenche a camada com blocos da arte. Cada celula de 'cells' e [coluna, linha, indice];
## indice -> atlas (indice % colunas, indice / colunas). Com 'fixo' >= 0, toda celula usa esse
## bloco.
static func preencher(layer: TileMapLayer, art_name: String, cells: Array, fixo := -1) -> void:
	var tex := Sprites.art(art_name)
	var cols := int(tex.get_width() / BLOCO)
	var rows := int(tex.get_height() / BLOCO)
	var source := TileSetAtlasSource.new()
	source.texture = tex
	source.texture_region_size = Vector2i(BLOCO, BLOCO)
	for ty in rows:
		for tx in cols:
			source.create_tile(Vector2i(tx, ty))
	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(BLOCO, BLOCO)
	tile_set.add_source(source, 0)
	layer.tile_set = tile_set
	layer.scale = Vector2(1, 1)
	for cell: Array in cells:
		var index: int = fixo if fixo >= 0 else cell[2]
		layer.set_cell(Vector2i(cell[0], cell[1]), 0, Vector2i(index % cols, index / cols))


## Troca os blocos da camada pelos blocos de topo da 'arte' (uma linha de variacoes, escolhidas
## pela posicao). Sem a camada ou sem a arte, nao faz nada.
static func enfeite_de_topo(chao: TileMapLayer, arte: String) -> void:
	if chao == null or arte.is_empty() or not Sprites.has_art(arte):
		return
	var n := maxi(1, int(Sprites.art(arte).get_width() / BLOCO))
	var cells: Array = []
	for c in chao.get_used_cells():
		cells.append([c.x, c.y, AutoTileGrama.hash_grama(c.x, c.y, SAL_ENFEITE_TOPO) % n])
	preencher(chao, arte, cells)
