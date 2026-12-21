extends SceneTree
## Grava um TileSet de 16x16 para cada atlas de assets/sprites/arte/fundo/tiles/ em
## assets/tilesets/fundo/ (rode o --import antes; os atlas vem de revisao_46_tilesets_fundo.py):
##   godot --headless --path . -s tools/arte/cria_tilesets_fundo.gd
## Tiles vazios ficam de fora. O sol e o estandarte sao um tile grande animado.

const ATLAS := "res://assets/sprites/arte/fundo/tiles/"
const SAIDA := "res://assets/tilesets/fundo/"
const T := Vector2i(16, 16)
## atlas -> [tamanho do tile em celulas, quadros, quadros por segundo]
const ANIMADOS := {"sol": [Vector2i(3, 3), 16, 4.5], "bandeira": [Vector2i(2, 3), 16, 8.0]}
const INTEIROS := {"lua": Vector2i(2, 2)}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(SAIDA)
	var gravados := 0
	for arquivo in ResourceLoader.list_directory(ATLAS):
		if arquivo.ends_with(".png"):
			gravados += int(_gravar(arquivo.get_basename()))
	print("TileSets gravados: %d" % gravados)
	quit()


func _gravar(nome: String) -> bool:
	var fonte := TileSetAtlasSource.new()
	fonte.texture = load(ATLAS + nome + ".png")
	fonte.texture_region_size = T
	if ANIMADOS.has(nome):
		_tile_animado(fonte, ANIMADOS[nome])
	elif INTEIROS.has(nome):
		fonte.create_tile(Vector2i.ZERO, INTEIROS[nome])
	else:
		_tiles_cheios(fonte)
	var tiles := TileSet.new()
	tiles.tile_size = T
	tiles.add_source(fonte, 0)
	var erro := ResourceSaver.save(tiles, SAIDA + nome + ".tres")
	if erro != OK:
		push_error("TileSet do fundo nao gravado: %s (%s)" % [nome, error_string(erro)])
	return erro == OK


func _tiles_cheios(fonte: TileSetAtlasSource) -> void:
	var imagem := fonte.texture.get_image()
	var grade := fonte.get_atlas_grid_size()
	for y in grade.y:
		for x in grade.x:
			if not imagem.get_region(Rect2i(Vector2i(x, y) * T, T)).is_invisible():
				fonte.create_tile(Vector2i(x, y))


## O tile fica centrado na celula: o desvio o poe com o canto de cima/esquerda nela.
func _tile_animado(fonte: TileSetAtlasSource, dados: Array) -> void:
	var tamanho: Vector2i = dados[0]
	fonte.create_tile(Vector2i.ZERO, tamanho)
	fonte.set_tile_animation_frames_count(Vector2i.ZERO, dados[1])
	fonte.set_tile_animation_speed(Vector2i.ZERO, dados[2])
	fonte.get_tile_data(Vector2i.ZERO, 0).texture_origin = -(tamanho - Vector2i.ONE) * T / 2
