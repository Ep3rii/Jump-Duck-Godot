extends RefCounted
## Consulta de colisao compartilhada (jogador, inimigos e, no futuro, objetos arrastaveis).
## Uso: const Solids := preload("res://scripts/nucleo/solids.gd")
##
## E solido:
## - todo no do grupo "solid" com get_rect() (block.gd, caixa.gd parada, porta.gd fechada,
##   plataforma.gd);
## - toda celula de um TileMapLayer do grupo "solid_tiles" cujo tile tenha o custom data
##   "solid" = true no TileSet. Assim da para desenhar o chao das fases novas direto no editor.
##
## A colisao e por retangulos (como a mascara do GameMaker): bordas que so se encostam
## NAO contam como colisao.
##
## Degrau FINO (tileset de pedra, linha 10: blocos 40/41 escada e 42 patamar, custom data
## "fino" = true): e de MAO UNICA. hits() NAO conta os finos (aves, inimigos, sombras e
## paredes atravessam); so quem pisa neles (pato e caixa) pergunta com hits_pe() / fino_em(),
## que contam o degrau fino apenas se o topo dele esta no pe ou abaixo (quem vem de baixo ou
## de lado passa). Os lances podem ficar em duas camadas (TileMapLayer "EscadasFrente" e
## "EscadasFundo", ambas no grupo "solid_tiles") para se cruzarem: com 'camada', so contam os
## degraus daquela camada (e os patamares de qualquer uma).


## Foto dos solidos do frame atual; evita varrer os grupos a cada pixel testado.
static func snapshot(tree: SceneTree) -> Array:
	return [tree.get_nodes_in_group("solid"), tree.get_nodes_in_group("solid_tiles")]


## exclude: solidos que nao contam (ex.: a propria caixa testando o proprio movimento).
static func hits(snap: Array, r: Rect2, exclude: Array = []) -> bool:
	for block in snap[0]:
		if not exclude.has(block) and r.intersects(block.get_rect()):
			return true
	for layer: TileMapLayer in snap[1]:
		if _layer_hits(layer, r):
			return true
	return false


## Algum corpo ocupa r? Contrato: todo no dos grupos "weight" (pato, caixa) e "enemy" implementa
## get_mask() -> Rect2. Portas e plataformas que voltam a ser solidas esperam o lugar ficar livre.
static func corpo_em(tree: SceneTree, r: Rect2) -> bool:
	for n in tree.get_nodes_in_group("weight") + tree.get_nodes_in_group("enemy"):
		if not n.is_queued_for_deletion() and r.intersects(n.get_mask()):
			return true
	return false


## Celulas da camada que r cobre, linha a linha (y por fora, x por dentro). Recuo minimo no fim
## do retangulo: encostar na borda do tile nao conta.
static func _celulas_sob(layer: TileMapLayer, r: Rect2) -> Array[Vector2i]:
	var a := layer.local_to_map(layer.to_local(r.position))
	var b := layer.local_to_map(layer.to_local(r.end - Vector2(0.01, 0.01)))
	var celulas: Array[Vector2i] = []
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			celulas.append(Vector2i(x, y))
	return celulas


static func _layer_hits(layer: TileMapLayer, r: Rect2) -> bool:
	var ts := layer.tile_set
	if ts == null or ts.get_custom_data_layer_by_name("solid") < 0:
		return false
	var tem_rampa := ts.get_custom_data_layer_by_name("rampa") >= 0
	var tem_fino := ts.get_custom_data_layer_by_name("fino") >= 0
	for cell in _celulas_sob(layer, r):
		var tile := layer.get_cell_tile_data(cell)
		if tile == null or not tile.get_custom_data("solid"):
			continue
		if tem_fino and tile.get_custom_data("fino"):
			continue  # degrau fino: so conta pisando por cima (fino_em)
		var rampa: int = tile.get_custom_data("rampa") if tem_rampa else 0
		if rampa == 0 or _escada_hits(layer, cell, rampa, r):
			return true
	return false


## Escada (bloco diagonal, tools/arte/escadas.py): 4 degraus de 4 px. rampa = 1 sobe para a
## direita, -1 sobe para a esquerda. Cada degrau e um retangulo do topo dele ate o pe do bloco.
static func _escada_hits(layer: TileMapLayer, cell: Vector2i, rampa: int, r: Rect2) -> bool:
	var origem := layer.to_global(layer.map_to_local(cell)) - Vector2(8, 8)
	for k in 4:
		var col := k if rampa > 0 else 3 - k
		var alto := 4.0 * (k + 1)
		if r.intersects(Rect2(origem.x + col * 4.0, origem.y + 16.0 - alto, 4.0, alto)):
			return true
	return false


## Como hits(), mas conta tambem os degraus finos que r toca com o topo no pe ou abaixo dele
## (pe = y do pe ANTES de mover, o fundo do retangulo atual). Use so para quem esta caindo ou
## parado; subindo (pulo) os finos nao contam.
static func hits_pe(snap: Array, r: Rect2, pe: float, exclude: Array = [],
		camada: TileMapLayer = null) -> bool:
	return hits(snap, r, exclude) or not fino_em(snap, r, pe, camada).is_empty()


## Degrau fino que r toca com o topo em pe ou abaixo: {"camada": TileMapLayer, "rampa": int,
## "topo": float} (rampa 1/-1 = lance, 0 = patamar). Vazio se nenhum. Com 'camada', os degraus
## de lance das outras camadas nao contam (os patamares de qualquer camada contam). Com
## 'sobe' (1/-1), so contam os lances que sobem para aquele lado (e os patamares).
static func fino_em(snap: Array, r: Rect2, pe: float, camada: TileMapLayer = null, sobe := 0) -> Dictionary:
	for layer: TileMapLayer in snap[1]:
		var achado := _fino_na_camada(layer, r, pe, camada, sobe)
		if not achado.is_empty():
			return achado
	return {}


## fino_em() numa camada so.
static func _fino_na_camada(layer: TileMapLayer, r: Rect2, pe: float, camada: TileMapLayer,
		sobe: int) -> Dictionary:
	var ts := layer.tile_set
	if ts == null or ts.get_custom_data_layer_by_name("fino") < 0:
		return {}
	var tem_rampa := ts.get_custom_data_layer_by_name("rampa") >= 0
	for cell in _celulas_sob(layer, r):
		var tile := layer.get_cell_tile_data(cell)
		if tile == null or not tile.get_custom_data("fino"):
			continue
		var rampa: int = tile.get_custom_data("rampa") if tem_rampa else 0
		if rampa != 0 and ((camada != null and layer != camada) or (sobe != 0 and rampa != sobe)):
			continue
		var topo := _fino_topo(layer, cell, rampa, r, pe)
		if not is_nan(topo):
			return {"camada": layer, "rampa": rampa, "topo": topo}
	return {}


## Topo do degrau fino da celula que r toca (com topo >= pe), ou NAN. Cada degrau fino e a laje
## de 4 px de cima do degrau solido equivalente: lance com 4 degraus de 4 px (topos 12, 8, 4, 0
## no bloco, como _escada_hits) e patamar com a laje de 4 px no topo do bloco.
static func _fino_topo(layer: TileMapLayer, cell: Vector2i, rampa: int, r: Rect2, pe: float) -> float:
	var origem := layer.to_global(layer.map_to_local(cell)) - Vector2(8, 8)
	if rampa == 0:
		if origem.y >= pe - 0.01 and r.intersects(Rect2(origem.x, origem.y, 16.0, 4.0)):
			return origem.y
		return NAN
	for k in 4:
		var col := k if rampa > 0 else 3 - k
		var topo := origem.y + 12.0 - 4.0 * k
		if topo >= pe - 0.01 and r.intersects(Rect2(origem.x + col * 4.0, topo, 4.0, 4.0)):
			return topo
	return NAN


## Escada embaixo do ponto (pe de alguem)? Usado para o pato descer degraus sem "cair".
static func escada_perto(snap: Array, p: Vector2, alcance := 6.0) -> bool:
	for layer: TileMapLayer in snap[1]:
		var ts := layer.tile_set
		if ts == null or ts.get_custom_data_layer_by_name("rampa") < 0:
			continue
		if _escada_na_camada(layer, p, alcance):
			return true
	return false


static func _escada_na_camada(layer: TileMapLayer, p: Vector2, alcance: float) -> bool:
	for dy in [0.0, alcance]:
		if _escada_na_linha(layer, p + Vector2(0.0, dy)):
			return true
	return false


## Algum bloco de escada (custom data "rampa") em ate 16 px para cada lado de p?
static func _escada_na_linha(layer: TileMapLayer, p: Vector2) -> bool:
	for dx in [-16.0, -8.0, 0.0, 8.0, 16.0]:
		var tile := layer.get_cell_tile_data(layer.local_to_map(layer.to_local(p + Vector2(dx, 0.0))))
		if tile != null and tile.get_custom_data("rampa") != 0:
			return true
	return false


## Caminho livre de a ate b para algo de 2*half px de lado (aves checam antes de mergulhar).
static func line_clear(snap: Array, a: Vector2, b: Vector2, half := 4.0) -> bool:
	var steps := maxi(1, ceili(a.distance_to(b) / 6.0))
	for i in steps + 1:
		var p := a.lerp(b, float(i) / steps)
		if hits(snap, Rect2(p.x - half, p.y - half, half * 2.0, half * 2.0)):
			return false
	return true
