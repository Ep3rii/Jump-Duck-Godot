class_name LeituraChaoAmbiente
extends RefCounted
## Le os solidos da fase para o Ambiente: preenche o mapa de solidos (onde os bichinhos nao voam)
## e escolhe os detalhes do topo e do teto de cada bloco.

const ACIMA := Vector2i(0, -1)
const ABAIXO := Vector2i(0, 1)
const SAL_TETO := 7
## Do centro do bloco ao canto de cima a esquerda.
const CANTO := Vector2(-8, -8)


## Blocos parados (nos do grupo "solid" com get_rect): caixas, plataformas e portas mudam de lugar.
static func ler_blocos_parados(nos_solidos: Array[Node], mapa: MapaSolidoAmbiente) -> void:
	for n in nos_solidos:
		var parado: bool = not (n.is_in_group("caixa") or n.is_in_group("plataforma")
			or n.is_in_group("plataforma_cai") or n.is_in_group("porta"))
		if parado and n.has_method("get_rect"):
			mapa.adicionar_retangulo(n.get_rect())


## Fundos de comodo (grupo comodo_fechado): camadas de tiles ou pecas com caixa_do_comodo. Do
## fundo da camada ate o fim da sala tambem fecha: ao buraco do piso so se chega por dentro.
static func ler_comodos(comodos: Array[Node], fim_da_sala: float, mapa: MapaSolidoAmbiente) -> void:
	for comodo in comodos:
		var camada := comodo as TileMapLayer
		if camada == null:
			mapa.fechar(comodo.caixa_do_comodo())
			continue
		for celula in camada.get_used_cells():
			var caixa := Rect2(camada.to_global(camada.map_to_local(celula)) + CANTO, CANTO * -2.0)
			if camada.get_cell_source_id(celula + Vector2i.DOWN) == -1:
				caixa.end.y = maxf(caixa.end.y, fim_da_sala)
			mapa.fechar(caixa)


## Camadas de blocos solidos: marca cada bloco no mapa e poe detalhes no topo (e, na torre, no
## teto) dos blocos expostos.
static func ler_camadas(camadas: Array[Node], torre: bool, mapa: MapaSolidoAmbiente,
		detalhes: DetalhesChaoAmbiente) -> void:
	var tetos: Array = []
	for camada: TileMapLayer in camadas:
		_ler_camada(camada, torre, mapa, detalhes, tetos)
	detalhes.adicionar_tetos(tetos, mapa)


static func _ler_camada(camada: TileMapLayer, torre: bool, mapa: MapaSolidoAmbiente,
		detalhes: DetalhesChaoAmbiente, tetos: Array) -> void:
	var chao := TipoAmbiente.chao_da_camada(camada)
	for cell in camada.get_used_cells():
		if _fino(camada, cell):
			continue  # degrau fino (escada de mao unica): sem musgo, teia nem entulho
		var centro := camada.to_global(camada.map_to_local(cell))
		mapa.marcar_bloco(centro, chao)
		var top_pos := centro + CANTO
		if not _bloco_cheio(camada, cell + ACIMA):
			detalhes.adicionar_topo(cell, top_pos, chao, torre)
		if torre and not _bloco_cheio(camada, cell + ABAIXO):
			tetos.append([top_pos + Vector2(0, 16), TipoAmbiente.hash_celula(cell, SAL_TETO)])


static func _bloco_cheio(camada: TileMapLayer, cell: Vector2i) -> bool:
	return camada.get_cell_source_id(cell) != -1 and not _fino(camada, cell)


## Degrau fino do tileset de pedra (custom data "fino", solids.gd): fica de fora dos enfeites.
static func _fino(camada: TileMapLayer, cell: Vector2i) -> bool:
	var dados := camada.get_cell_tile_data(cell)
	if dados == null:
		return false
	return camada.tile_set.get_custom_data_layer_by_name("fino") >= 0 and bool(dados.get_custom_data("fino"))
