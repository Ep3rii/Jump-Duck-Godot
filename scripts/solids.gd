extends RefCounted
## Consulta de colisao compartilhada (jogador, inimigos e, no futuro, objetos arrastaveis).
## Uso: const Solids := preload("res://scripts/solids.gd")
##
## E solido:
## - todo no do grupo "solid" com get_rect() (block.gd, caixa.gd parada, porta.gd fechada,
##   plataforma.gd);
## - toda celula de um TileMapLayer do grupo "solid_tiles" cujo tile tenha o custom data
##   "solid" = true no TileSet. Assim da para desenhar o chao das fases novas direto no editor.
##
## A colisao e por retangulos (como a mascara do GameMaker): bordas que so se encostam
## NAO contam como colisao.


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


static func _layer_hits(layer: TileMapLayer, r: Rect2) -> bool:
	var ts := layer.tile_set
	if ts == null or ts.get_custom_data_layer_by_name("solid") < 0:
		return false
	# Recuo minimo no fim do retangulo: encostar na borda do tile nao conta.
	var a := layer.local_to_map(layer.to_local(r.position))
	var b := layer.local_to_map(layer.to_local(r.end - Vector2(0.01, 0.01)))
	var tem_rampa := ts.get_custom_data_layer_by_name("rampa") >= 0
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			var data := layer.get_cell_tile_data(Vector2i(x, y))
			if data == null or not data.get_custom_data("solid"):
				continue
			var rampa: int = data.get_custom_data("rampa") if tem_rampa else 0
			if rampa == 0 or _escada_hits(layer, Vector2i(x, y), rampa, r):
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


## Escada embaixo do ponto (pe de alguem)? Usado para o pato descer degraus sem "cair".
static func escada_perto(snap: Array, p: Vector2, alcance := 6.0) -> bool:
	for layer: TileMapLayer in snap[1]:
		var ts := layer.tile_set
		if ts == null or ts.get_custom_data_layer_by_name("rampa") < 0:
			continue
		for dy in [0.0, alcance]:
			for dx in [-16.0, -8.0, 0.0, 8.0, 16.0]:
				var c := layer.local_to_map(layer.to_local(p + Vector2(dx, dy)))
				var data := layer.get_cell_tile_data(c)
				if data != null and data.get_custom_data("rampa") != 0:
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
