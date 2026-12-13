class_name AutoTileGrama
extends RefCounted
## Auto-tile dos tilesets de blocos de 16 px (grama e pedra usam os mesmos indices, linha*4 +
## coluna, ver tools/arte/pedra.py): escolhe de novo o bloco de cada celula pelos vizinhos --
## pontas, topo, interior, plataformas, coluna de 1 bloco, teto de terra, canto interno no pe dos
## degraus e variacoes (topo e terra) escolhidas pela posicao (sempre as mesmas).

const GRASS_TOP_VARIANTS: Array[int] = [16, 17, 18, 19]
const GRASS_DIRT_VARIANTS: Array[int] = [20, 21, 22, 23]
const GRASS_PLATFORM_ROW := 8  # tronco e ponte: colocados a mao, o auto-tile nao mexe
const ESCADA_ROW := 9  # escadas (blocos diagonais): contam como vizinho cheio, mas nao mudam
const ESCADA_FINA_ROW := 10  # degraus finos (pedra): nao mudam e NAO contam como vizinho cheio
const TAPETE_ROW := 11  # piso com tapete (pedra): conta como vizinho cheio, mas nao muda
## Fracao (em 100) de topos e de terras que ganham uma variacao em vez do bloco liso.
const TOPO_VARIADO_ATE := 35
const TERRA_VARIADA_ATE := 22


## Os vizinhos contam em TODAS as camadas juntas: o fim de fase que mistura o chao com o tileset
## da proxima fase (camada "TerrenoSeguinte", outro tile_set) emenda topo com topo, sem ponta de
## barranco onde um tileset encontra o outro. 'linhas' = altura da sala em blocos.
static func retile(camadas: Array[TileMapLayer], linhas: int) -> void:
	var todas := {}  # vizinhos cheios de todas as camadas juntas
	var proprias := {}  # camada -> [celulas que o auto-tile troca]
	for camada in camadas:
		proprias[camada] = _celulas_trocaveis(camada, todas)
	for camada in camadas:
		for c: Vector2i in proprias[camada]:
			var idx := tile_para(todas, c, linhas)
			camada.set_cell(c, 0, Vector2i(idx % 4, idx / 4))


## Marca em 'todas' as celulas cheias da camada e devolve as que o auto-tile troca (escadas e
## tapete sao colocados a mao).
static func _celulas_trocaveis(camada: TileMapLayer, todas: Dictionary) -> Array[Vector2i]:
	var troca: Array[Vector2i] = []
	for c in camada.get_used_cells():
		var linha := camada.get_cell_atlas_coords(c).y
		if linha == GRASS_PLATFORM_ROW or linha == ESCADA_FINA_ROW:
			continue
		todas[c] = true
		if linha != ESCADA_ROW and linha != TAPETE_ROW:
			troca.append(c)
	return troca


static func hash_grama(x: int, y: int, salt: int) -> int:
	return absi((x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)) % 100


static func _cheia(celulas: Dictionary, c: Vector2i, linhas: int) -> bool:
	return c.y >= linhas or celulas.has(c)  # abaixo da sala conta como cheio


## Indice do bloco para a celula c, pelos vizinhos cheios em 'celulas'.
static func tile_para(celulas: Dictionary, c: Vector2i, linhas: int) -> int:
	var cima := _cheia(celulas, c + Vector2i(0, -1), linhas)
	var baixo := _cheia(celulas, c + Vector2i(0, 1), linhas)
	var esq := _cheia(celulas, c + Vector2i(-1, 0), linhas)
	var dir := _cheia(celulas, c + Vector2i(1, 0), linhas)
	if not cima and not baixo:
		return _bloco_de_plataforma(esq, dir)
	if not cima:
		return _bloco_de_topo(c, esq, dir)
	if not baixo:
		return _bloco_de_teto(esq, dir)
	return _bloco_de_miolo(celulas, c, linhas, esq, dir)


## Sem vizinho em cima nem embaixo: plataforma de 1 bloco de altura.
static func _bloco_de_plataforma(esq: bool, dir: bool) -> int:
	if not esq and not dir:
		return 7
	if not esq:
		return 8
	if not dir:
		return 10
	return 9


static func _bloco_de_topo(c: Vector2i, esq: bool, dir: bool) -> int:
	if not esq and not dir:
		return 25  # topo de coluna de 1 bloco
	if not esq:
		return 4
	if not dir:
		return 6
	var h := hash_grama(c.x, c.y, 0)
	return GRASS_TOP_VARIANTS[h % 4] if h < TOPO_VARIADO_ATE else 5


## Fundo exposto: teto de terra.
static func _bloco_de_teto(esq: bool, dir: bool) -> int:
	if not esq and not dir:
		return 27
	if not esq:
		return 28
	if not dir:
		return 30
	return 29


static func _bloco_de_miolo(celulas: Dictionary, c: Vector2i, linhas: int, esq: bool, dir: bool) -> int:
	if not esq and not dir:
		return 26  # meio de coluna de 1 bloco
	if not esq:
		return 12
	if not dir:
		return 14
	if not _cheia(celulas, c + Vector2i(-1, -1), linhas):
		return 11  # canto interno: a grama do chao mais baixo faz a curva
	if not _cheia(celulas, c + Vector2i(1, -1), linhas):
		return 24
	return terra_do_miolo(c)


## Bloco de terra cheia da celula c: o liso (13) ou, em TERRA_VARIADA_ATE % das celulas, uma das
## variantes com pedrinhas (sempre a mesma para a mesma celula). A cortina da arena
## (cortina_arena.gd) usa a mesma escolha na parede de terra.
static func terra_do_miolo(c: Vector2i) -> int:
	var h := hash_grama(c.x, c.y, 7)
	return GRASS_DIRT_VARIANTS[h % 4] if h < TERRA_VARIADA_ATE else 13
