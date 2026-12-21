class_name CamadaFundo
extends TileMapLayer
## Uma camada de tiles do fundo (16x16), parada no nivel e sem colisao. As linhas contam da base do
## fundo: -1 e a primeira linha acima dela.

const TILESET := "res://assets/tilesets/fundo/%s.tres"
const FONTE := 0


func _init(nome: String, tiles: String, tinta := Color.WHITE) -> void:
	name = nome
	tile_set = load(TILESET % tiles)
	modulate = tinta
	collision_enabled = false
	navigation_enabled = false


## Tamanho do atlas em tiles.
func tamanho() -> Vector2i:
	return (tile_set.get_source(FONTE) as TileSetAtlasSource).get_atlas_grid_size()


## Copia um pedaco do atlas com o canto de cima/esquerda na celula 'canto' (so entre as colunas 'faixa').
func carimbar(canto: Vector2i, pedaco: Rect2i, faixa: Vector2i) -> void:
	var fonte := tile_set.get_source(FONTE) as TileSetAtlasSource
	for y in pedaco.size.y:
		for x in pedaco.size.x:
			var celula := canto + Vector2i(x, y)
			var no_atlas := pedaco.position + Vector2i(x, y)
			if celula.x >= faixa.x and celula.x < faixa.y and fonte.has_tile(no_atlas):
				set_cell(celula, FONTE, no_atlas)


## O atlas inteiro repetido na horizontal, com a ultima linha dele na linha 'embaixo' e uma das
## repeticoes comecando na coluna 'comeco'.
func repetir(comeco: int, embaixo: int, faixa: Vector2i) -> void:
	var atlas := tamanho()
	var coluna := comeco - ceili((comeco - faixa.x) / float(atlas.x)) * atlas.x
	while coluna < faixa.y:
		carimbar(Vector2i(coluna, embaixo - atlas.y + 1), Rect2i(Vector2i.ZERO, atlas), faixa)
		coluna += atlas.x


## Continua a peca para baixo, da linha 'de' ate 'ate', com o tile do canto de baixo dela.
func encher(de: int, ate: int, faixa: Vector2i) -> void:
	var tile := Rect2i(0, tamanho().y - 1, 1, 1)
	for linha in range(de, ate + 1):
		for coluna in range(faixa.x, faixa.y):
			carimbar(Vector2i(coluna, linha), tile, faixa)
