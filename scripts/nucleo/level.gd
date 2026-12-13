class_name Level
extends Node2D
## Base de toda fase. Cada fase e uma cena cujo no raiz usa este script (ou um que herda dele).
## Ela avisa o Game quando entra (tamanho da sala) e quando fica pronta (begin_level).
## A ordem das fases e o nome mostrado nas telas ficam em Game.fases.lista.
##
## Para uma fase nova: duplique uma cena de fase, ajuste os @export abaixo e, se precisar
## montar algo em codigo (tiles gerados etc.), sobrescreva _build_level().

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Identificador da fase = id em Game.fases.lista (padrao: nome do arquivo da cena; fases em
## subpastas de scenes/ precisam do caminho, ex. "testes/fase_teste").
@export var level_id := ""
## Tamanho da sala em pixels (limite da camera e da rede de seguranca do jogador).
@export var room_size := Vector2i(320, 180)
## Quanto a camera olha acima (negativo) ou abaixo (positivo) do pato. O original usa -50
## (mais ceu); fases com agua embaixo das plataformas ficam melhores com 0.
@export var camera_offset_y := -50.0
## Comeco da fase: o pato entra andando pela borda da tela ate o ponto inicial (player.gd,
## estado "chegando"), como continuacao do fim da fase anterior (placa com seta, saida.gd).
## A camera ja fica no enquadramento do ponto inicial; o trecho da borda ate ele deve ser chao
## plano na altura do pe (o pato anda sem colisao).
@export var entrada_andando := false
## Por qual borda ele entra: 0 = automatico (a borda da sala mais perto do ponto inicial),
## 1 = pela esquerda, 2 = pela direita.
@export_enum("Automático", "Pela esquerda", "Pela direita") var entrada_lado := 0
## Legado: o portal de chegada saiu do jogo. Cena antiga com "portal_inicio = ..." (ainda nao
## regerada) conta como entrada_andando = true. Fica guardado (sem aparecer no inspetor) para o
## editor nao apagar o campo dessas cenas ao salvar.
@export_storage var portal_inicio := ""


# _enter_tree roda antes do _ready dos filhos (a camera precisa do tamanho da sala).
func _enter_tree() -> void:
	if level_id.is_empty():
		level_id = scene_file_path.get_file().get_basename()
	Game.sala.room = level_id
	Game.sala.room_width = room_size.x
	Game.sala.room_height = room_size.y
	Game.sala.camera_offset_y = camera_offset_y


func _ready() -> void:
	_build_level()
	_retile_grass()
	_camadas_de_escada()
	_estrada_do_fim()
	# a moldura (paredes e teto fora da sala) so segura o pato; com a camera afastada ela
	# aparecia nas salas mais baixas que a tela
	var frame := get_node_or_null("Moldura")
	if frame != null:
		frame.visible = false
	_entrada_andando()
	var amb := Node2D.new()
	amb.name = "Ambiente"
	amb.set_script(preload("res://scripts/cenario/ambiente.gd"))
	add_child(amb)
	_limpa_ambiente.call_deferred(amb)  # depois do _scan_ground (tambem adiado) do ambiente
	# luz e sombra: sombras no chao (acima do terreno e das plataformas, abaixo dos bichos) e
	# a pelicula de luz ambiente / tochas (acima do mundo, abaixo do HUD)
	var sombras := Node2D.new()
	sombras.name = "Sombras"
	sombras.z_index = -690
	sombras.set_script(preload("res://scripts/cenario/sombras.gd"))
	add_child(sombras)
	var luz := CanvasLayer.new()
	luz.name = "Luz"
	luz.set_script(preload("res://scripts/cenario/luz.gd"))
	add_child(luz)
	Game.begin_level(self)


func _entrada_andando() -> void:
	if not entrada_andando and portal_inicio.is_empty():
		return
	var p := get_tree().get_first_node_in_group("player")
	if p == null or not is_ancestor_of(p) or not p.has_method("entrar_andando"):
		return
	var lado := -1
	if entrada_lado == 2 or (entrada_lado == 0 and p.position.x > room_size.x * 0.5):
		lado = 1
	p.entrar_andando(lado)


## Fim de fase ao ar livre: a camada de enfeite "ChaoSeguinte" (tools/fases/mescla_fim.py, por
## cima do topo do Terreno) vira estrada de terra batida, com os blocos de topo de
## cenario/estrada.png (tools/arte/revisao_16_estrada.py; 4 variacoes pela posicao).
## A camada "ChaoAnterior" (opcional, mesmo formato) faz o mesmo no COMECO da fase: a fase que
## comeca onde a anterior terminou em estrada mostra a mesma estrada nos primeiros blocos.
## Para outro enfeite de topo (ou nenhum: "" deixa os tiles da camada como estao, por exemplo
## blocos do tileset do brejo pintados no editor), mude arte_chao_seguinte / arte_chao_anterior.
const ESTRADA_ARTE := "cenario/estrada"
## Enfeite de topo da camada ChaoSeguinte (tira de blocos de 16 px em assets/sprites/arte/).
@export var arte_chao_seguinte := ESTRADA_ARTE
## Enfeite de topo da camada ChaoAnterior.
@export var arte_chao_anterior := ESTRADA_ARTE


func _estrada_do_fim() -> void:
	_enfeite_de_topo("ChaoSeguinte", arte_chao_seguinte)
	_enfeite_de_topo("ChaoAnterior", arte_chao_anterior)


func _enfeite_de_topo(nome: String, arte: String) -> void:
	var chao := get_node_or_null(nome) as TileMapLayer
	if chao == null or arte.is_empty() or not Sprites.has_art(arte):
		return
	var n := maxi(1, int(Sprites.art(arte).get_width() / 16))
	var cells: Array = []
	for c in chao.get_used_cells():
		cells.append([c.x, c.y, _grass_hash(c.x, c.y, 3) % n])
	fill_layer_art(chao, arte, cells)


## O Ambiente (ambiente.gd) poe tufos e florzinhas no topo de todo bloco solido; na estrada do
## fim (ChaoSeguinte / ChaoAnterior) e na pedra da torre que chega no fim de uma fase ao ar livre
## (TerrenoSeguinte) eles nao combinam: saem (pedrinhas ficam). Os detalhes do brejo (capim,
## broto de junco, cogumelo) saem tambem.
const TIRA_NA_ESTRADA := ["tufo", "flor", "capim", "broto", "cogumelo"]


func _limpa_ambiente(amb: Node) -> void:
	if not is_instance_valid(amb):
		return
	var cobertos := {}
	for nome in ["ChaoSeguinte", "ChaoAnterior", "TerrenoSeguinte"]:
		var l := get_node_or_null(nome) as TileMapLayer
		if l == null or tileset_do_brejo(l):
			continue  # TerrenoSeguinte do brejo/grama umida: os detalhes dele sao do proprio chao
		for c in l.get_used_cells():
			var centro := l.to_global(l.map_to_local(c))
			cobertos[Vector2i(floori(centro.x / 16.0), floori(centro.y / 16.0))] = true
	if cobertos.is_empty():
		return
	var detalhes = amb.get("_details")
	if not (detalhes is Array):
		return
	var fica: Array = []
	for d: Array in detalhes:
		var p: Vector2 = d[0]
		var kind: String = str(d[1])
		# o detalhe fica no topo do bloco (p.y = beira de cima): o bloco e o de baixo
		var bloco := Vector2i(floori(p.x / 16.0), floori((p.y + 8.0) / 16.0))
		if kind in TIRA_NA_ESTRADA and cobertos.has(bloco):
			continue
		fica.append(d)
	detalhes.clear()
	detalhes.append_array(fica)
	amb.queue_redraw()


## Camada com o tileset do brejo ou da grama umida (tools/arte/revisao_19_brejo_tiles.py): os
## detalhes que o Ambiente poe nela ja combinam com ela.
static func tileset_do_brejo(l: TileMapLayer) -> bool:
	return tileset_nome(l).contains("brejo") or tileset_nome(l).contains("umida")


## Caminho da textura da fonte 0 do tile_set da camada ("" se nao tiver).
static func tileset_nome(l: TileMapLayer) -> String:
	if l == null or l.tile_set == null or not l.tile_set.has_source(0):
		return ""
	var src := l.tile_set.get_source(0) as TileSetAtlasSource
	if src == null or src.texture == null:
		return ""
	return src.texture.resource_path


## Camadas dos degraus finos (solids.gd): "EscadasFrente" desenha na frente do pato (ele passa
## atras dela andando na camada do fundo) e "EscadasFundo" atras dele, na frente do terreno.
const Z_ESCADAS_FRENTE := -480  # pato -500, caixa carregada -450
const Z_ESCADAS_FUNDO := -790  # terreno -800, mecanicas -750


func _camadas_de_escada() -> void:
	var frente := get_node_or_null("EscadasFrente") as TileMapLayer
	if frente != null:
		frente.z_index = Z_ESCADAS_FRENTE
	var fundo := get_node_or_null("EscadasFundo") as TileMapLayer
	if fundo != null:
		fundo.z_index = Z_ESCADAS_FUNDO


## Sobrescreva para montar partes da fase em codigo.
func _build_level() -> void:
	pass


## Preenche a camada com blocos da arte (blocos de 16 px).
## Cada celula de 'cells' e [coluna, linha, indice]; indice -> atlas (indice % colunas,
## indice / colunas). Com 'fixo' >= 0, toda celula usa esse bloco.
func fill_layer_art(layer: TileMapLayer, art_name: String, cells: Array, fixo := -1) -> void:
	var tex := Sprites.art(art_name)
	var cols := int(tex.get_width() / 16)
	var rows := int(tex.get_height() / 16)
	var source := TileSetAtlasSource.new()
	source.texture = tex
	source.texture_region_size = Vector2i(16, 16)
	for ty in rows:
		for tx in cols:
			source.create_tile(Vector2i(tx, ty))
	var tile_set := TileSet.new()
	tile_set.tile_size = Vector2i(16, 16)
	tile_set.add_source(source, 0)
	layer.tile_set = tile_set
	layer.scale = Vector2(1, 1)
	for cell: Array in cells:
		var index: int = fixo if fixo >= 0 else cell[2]
		layer.set_cell(Vector2i(cell[0], cell[1]), 0, Vector2i(index % cols, index / cols))



# ------------------------------------------------------------- auto-tile do tileset de grama
## Indices (linha*4 + coluna) das variacoes do tileset de grama novo (assets/sprites/arte/).
const GRASS_TOP_VARIANTS := [16, 17, 18, 19]
const GRASS_DIRT_VARIANTS := [20, 21, 22, 23]
const GRASS_PLATFORM_ROW := 8  # tronco e ponte: colocados a mao, o auto-tile nao mexe
const ESCADA_ROW := 9  # escadas (blocos diagonais): contam como vizinho cheio, mas nao mudam
const ESCADA_FINA_ROW := 10  # degraus finos (pedra): nao mudam e NAO contam como vizinho cheio
const TAPETE_ROW := 11  # piso com tapete (pedra): conta como vizinho cheio, mas nao muda


## Escolhe de novo o bloco de cada celula das camadas de grama pelos vizinhos: pontas, topo,
## interior, plataformas, coluna de 1 bloco, teto de terra, canto interno no pe dos degraus e
## variacoes (topo e terra) escolhidas pela posicao (sempre as mesmas).
## Os vizinhos contam em TODAS as camadas de blocos de 16 da fase: o fim de fase que mistura o
## chao com o tileset da proxima fase (camada "TerrenoSeguinte", outro tile_set) emenda topo com
## topo, sem ponta de barranco onde um tileset encontra o outro.
func _retile_grass() -> void:
	var rows := int(room_size.y / 16)
	var camadas: Array[TileMapLayer] = []
	var todas := {}  # vizinhos cheios de todas as camadas juntas
	var proprias := {}  # camada -> [celulas que o auto-tile troca]
	for layer: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		if not is_ancestor_of(layer) or layer.tile_set == null:
			continue
		if layer.tile_set.tile_size != Vector2i(16, 16):
			continue  # so os tilesets novos (grama e pedra, blocos de 16)
		var troca: Array[Vector2i] = []
		for c in layer.get_used_cells():
			var linha := layer.get_cell_atlas_coords(c).y
			var cheia := linha != GRASS_PLATFORM_ROW and linha != ESCADA_FINA_ROW
			if cheia:
				todas[c] = true
			# escadas e tapete sao colocados a mao: o auto-tile nao troca
			if cheia and linha != ESCADA_ROW and linha != TAPETE_ROW:
				troca.append(c)
		camadas.append(layer)
		proprias[layer] = troca
	for layer in camadas:
		for c: Vector2i in proprias[layer]:
			var idx := _grass_tile_for(todas, c, rows)
			layer.set_cell(c, 0, Vector2i(idx % 4, idx / 4))


static func _grass_hash(x: int, y: int, salt: int) -> int:
	return absi((x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)) % 100


static func _grass_has(cells: Dictionary, c: Vector2i, rows: int) -> bool:
	return c.y >= rows or cells.has(c)  # abaixo da sala conta como cheio


static func _grass_tile_for(cells: Dictionary, c: Vector2i, rows: int) -> int:
	var up := _grass_has(cells, c + Vector2i(0, -1), rows)
	var dn := _grass_has(cells, c + Vector2i(0, 1), rows)
	var lf := _grass_has(cells, c + Vector2i(-1, 0), rows)
	var rt := _grass_has(cells, c + Vector2i(1, 0), rows)
	if not up:
		if not dn:
			if not lf and not rt:
				return 7
			if not lf:
				return 8
			if not rt:
				return 10
			return 9
		if not lf and not rt:
			return 25  # topo de coluna de 1 bloco
		if not lf:
			return 4
		if not rt:
			return 6
		var h := _grass_hash(c.x, c.y, 0)
		return GRASS_TOP_VARIANTS[h % 4] if h < 35 else 5
	if not dn:  # fundo exposto: teto de terra
		if not lf and not rt:
			return 27
		if not lf:
			return 28
		if not rt:
			return 30
		return 29
	if not lf and not rt:
		return 26  # meio de coluna de 1 bloco
	if not lf:
		return 12
	if not rt:
		return 14
	if not _grass_has(cells, c + Vector2i(-1, -1), rows):
		return 11  # canto interno: a grama do chao mais baixo faz a curva
	if not _grass_has(cells, c + Vector2i(1, -1), rows):
		return 24
	var h2 := _grass_hash(c.x, c.y, 7)
	return GRASS_DIRT_VARIANTS[h2 % 4] if h2 < 22 else 13
