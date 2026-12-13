@tool
class_name TilesetCamada
extends RefCounted
## Leitura do tileset de uma camada de blocos (fonte 0): a fase, o ambiente e a agua escolhem
## enfeites pelo nome da textura (tools/arte/revisao_19_brejo_tiles.py nomeia as do brejo e da
## grama umida).


## Caminho da textura da fonte 0 do tile_set da camada ("" se nao tiver).
static func caminho_textura(camada: TileMapLayer) -> String:
	if camada == null or camada.tile_set == null or not camada.tile_set.has_source(0):
		return ""
	var fonte := camada.tile_set.get_source(0) as TileSetAtlasSource
	if fonte == null or fonte.texture == null:
		return ""
	return fonte.texture.resource_path


## Camada com o tileset do brejo ou da grama umida: os detalhes que o Ambiente poe nela ja
## combinam com ela.
static func do_brejo(camada: TileMapLayer) -> bool:
	var caminho := caminho_textura(camada)
	return caminho.contains("brejo") or caminho.contains("umida")
