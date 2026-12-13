@tool
class_name FundoSemFloresAgua
extends RefCounted
## Chao debaixo d'agua: na fileira de tiles logo abaixo do lago, os topos de grama com flores ou
## cogumelo viram grama lisa do mesmo tileset (flor debaixo d'agua parecia gramado seco).

## Topos com flores/cogumelo (5 margaridas, 17 flores amarelas, 19 cogumelo) e o 16 (grama lisa).
const TOPO_COM_FLORES: Array[Vector2i] = [Vector2i(1, 1), Vector2i(1, 4), Vector2i(3, 4)]
const TOPO_LISO := Vector2i(0, 4)
const BLOCO := 16.0


## 'origem' = canto inferior esquerdo do lago (mundo); 'largura' em blocos.
static func trocar(camadas: Array[Node], origem: Vector2, largura: int) -> void:
	for layer: TileMapLayer in camadas:
		if _de_grama(layer):
			_trocar_na_camada(layer, origem, largura)


static func _trocar_na_camada(layer: TileMapLayer, origem: Vector2, largura: int) -> void:
	for i in largura:
		var c := layer.local_to_map(layer.to_local(origem + Vector2(i * BLOCO + 8.0, 8.0)))
		if layer.get_cell_source_id(c) == 0 and layer.get_cell_atlas_coords(c) in TOPO_COM_FLORES:
			layer.set_cell(c, 0, TOPO_LISO)


## Camada de blocos de 16 px com tileset de grama ou do brejo.
static func _de_grama(layer: TileMapLayer) -> bool:
	if layer.tile_set == null or layer.tile_set.tile_size != Vector2i(16, 16):
		return false
	var caminho := TilesetCamada.caminho_textura(layer)
	return caminho.contains("grama") or caminho.contains("brejo")
