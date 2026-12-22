class_name SecaoFundo
extends RefCounted
## Cenario de fundo (pedido 2026-12-21): nenhum parallax no jogo; tudo em TileMapLayer parado no nivel,
## com o ceu pela fase e as nuvens pelo clima dela.

const SUFIXOS_DE_CODIGO: Array[String] = ["gd", "tscn"]
const FAIXA := Vector2i(0, 120)
const ALTO := 30
const TORRE_POR_DENTRO: Array[String] = ["fase4", "fase5", "fase6", "fase7", "fase8"]
const PECAS_PENDURADAS: Array[int] = [TipoDecoracao.TAPECARIA, TipoDecoracao.RETRATO, TipoDecoracao.JANELA_GRADE,
	TipoDecoracao.ESCUDO, TipoDecoracao.QUADROS, TipoDecoracao.JANELA_QUEBRADA]
const BORDA_VAZIA := 6.0  # px transparentes em volta da janela e do estandarte

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_sem_parallax_no_projeto()
	_nuvens_pelo_clima()
	_fundo_proprio_por_fase()
	await _cada_fase_parada_no_nivel()
	await _janelas_sem_sobrepor_enfeites()
	await _colunas_sem_cortar_enfeites()
	await _claustro_com_nuvens()


## Nenhuma cena nem script cria no de parallax (ParallaxBackground, ParallaxLayer, Parallax2D) nem
## aponta para o sistema antigo.
func _sem_parallax_no_projeto() -> void:
	print("-- fundo: sem parallax no projeto")
	var achados: Array[String] = []
	for pasta: String in ["res://scenes", "res://scripts"]:
		_procurar_parallax(pasta, achados)
	verifica.check(achados.is_empty(), "nenhuma cena ou script usa parallax (%s)" % [achados])


func _procurar_parallax(pasta: String, achados: Array[String]) -> void:
	for sub in DirAccess.get_directories_at(pasta):
		_procurar_parallax(pasta.path_join(sub), achados)
	for arquivo in DirAccess.get_files_at(pasta):
		if not SUFIXOS_DE_CODIGO.has(arquivo.get_extension()):
			continue
		var caminho := pasta.path_join(arquivo)
		var texto := FileAccess.get_file_as_string(caminho)
		if texto.contains("Parallax") or arquivo.contains("parallax"):
			achados.append(caminho)


func _nuvens_pelo_clima() -> void:
	print("-- fundo: nuvens pelo clima")
	var quantas := {}
	for clima: String in ["", "folhas", "chuva", "temporal"]:
		var camadas := CeuFundo.montar(TemasFundo.do_tema(TemasFundo.Tema.FAZENDA), clima, FAIXA, ALTO)
		quantas[clima] = _camada(camadas, "Nuvens").get_used_cells().size()
		verifica.check((_camada(camadas, "Astro") == null) == (clima in ["chuva", "temporal"]), "clima '%s': sol so sem chuva" % clima)
		for camada in camadas:
			camada.free()
	verifica.check(quantas[""] > 0 and quantas["folhas"] > quantas[""] and quantas["chuva"] > quantas["folhas"] and quantas["temporal"] == quantas["chuva"],
		"aberto < ventoso < chuva em nuvens (%s)" % [quantas])


func _camada(camadas: Array[CamadaFundo], nome: String) -> CamadaFundo:
	for camada in camadas:
		if camada.name == nome:
			return camada
	return null


func _fundo_proprio_por_fase() -> void:
	print("-- fundo proprio de cada fase")
	var horizontes := {}
	var paredes := {}
	for tema: int in TemasFundo.Tema.values():
		var dados := TemasFundo.do_tema(tema)
		if dados.has("parede"):
			paredes[dados["parede"]] = true
		elif not String(dados["horizonte"]).is_empty():
			horizontes[dados["horizonte"]] = true
	verifica.check(horizontes.size() == 5, "5 fases ao ar livre, 5 horizontes (%s)" % [horizontes.keys()])
	verifica.check(paredes.size() == 5, "5 andares da torre, 5 paredes (%s)" % [paredes.keys()])


## Em cada fase o fundo so tem TileMapLayer com tiles, e nada dele sai do lugar com a camera andando.
func _cada_fase_parada_no_nivel() -> void:
	print("-- fundo: camadas de tiles paradas em cada fase")
	for fase: Dictionary in Game.fases.lista:
		var id: String = fase["id"]
		Game.estado.game_state = "playing"
		Game.room_goto(id)
		await mundo.wait_level()
		await comandos.frames(3)
		var fundo: FundoFase = mundo.node("Fundo")
		var camadas := fundo.get_children()
		var antes := camadas.map(func(c: Node2D) -> Vector2: return c.global_position)
		mundo.player().position.x += 200.0
		await comandos.frames(20)
		var depois := camadas.map(func(c: Node2D) -> Vector2: return c.global_position)
		var so_tiles := camadas.all(func(c: Node) -> bool:
			return c is TileMapLayer and (c as TileMapLayer).tile_set != null)
		verifica.check(camadas.size() >= 3 and so_tiles and antes == depois,
			"%s: %d camadas de tiles, nenhuma segue a camera" % [id, camadas.size()])


## Sala do trono: os estandartes do cenario e as janelas do fundo nao ficam um em cima do outro.
func _janelas_sem_sobrepor_enfeites() -> void:
	print("-- fundo: janelas e estandartes da parede longe dos enfeites")
	Game.room_goto("fase5")
	await mundo.wait_level()
	await comandos.frames(3)
	var batidas: Array[String] = []
	for nome: String in ["Janelas", "Estandartes"]:
		var camada: TileMapLayer = mundo.node("Fundo/" + nome)
		for celula in camada.get_used_cells():
			var ret := Rect2(Vector2(celula * 16), Vector2(16, 16)).grow(-BORDA_VAZIA)
			for enfeite: Decoracao in arvore.get_nodes_in_group("enfeite_torre"):
				if ret.intersects(enfeite.caixa_enfeite()):
					batidas.append("%s em %s" % [enfeite.name, ret.position])
	verifica.check(batidas.is_empty(), "nada sobreposto na parede do trono (%s)" % [batidas])


## Em cada andar da torre: nenhuma janela, estandarte ou peca pendurada fica atravessada por uma coluna,
## e as janelas nao encostam nos estandartes (revisao da arte, 2026-12-22).
func _colunas_sem_cortar_enfeites() -> void:
	print("-- fundo: colunas da torre sem cortar nada da parede")
	for id in TORRE_POR_DENTRO:
		Game.room_goto(id)
		await mundo.wait_level()
		await comandos.frames(3)
		var colunas := _celulas_do_fundo("Colunas")
		var janelas := _celulas_do_fundo("Janelas")
		var estandartes := _celulas_do_fundo("Estandartes")
		var cortados := _em_comum(janelas, colunas) + _em_comum(estandartes, colunas) + _em_comum(estandartes, janelas)
		verifica.check(not janelas.is_empty() and cortados.is_empty(),
			"%s: %d celulas de janela, nenhuma cortada (%s)" % [id, janelas.size(), cortados])
		var tampadas := _tampadas(janelas + estandartes)
		verifica.check(tampadas.is_empty(), "%s: nenhum mecanismo na frente de janela ou estandarte (%s)" % [id, tampadas])
		var pecas := _pecas_cortadas(colunas)
		verifica.check(pecas.is_empty(), "%s: nenhuma peca da parede cortada por coluna (%s)" % [id, pecas])


## Celulas de 16 px cobertas pela camada do fundo (um estandarte e um tile so, maior que a celula).
func _celulas_do_fundo(nome: String) -> Array[Vector2i]:
	var camada: TileMapLayer = mundo.node("Fundo/" + nome)
	var celulas: Array[Vector2i] = []
	for celula in camada.get_used_cells():
		if nome != "Estandartes":
			celulas.append(celula)
			continue
		for i in TorreFundo.ESTANDARTE.x * TorreFundo.ESTANDARTE.y:
			celulas.append(celula + Vector2i(i % TorreFundo.ESTANDARTE.x, i / TorreFundo.ESTANDARTE.x))
	return celulas


func _em_comum(umas: Array[Vector2i], outras: Array[Vector2i]) -> Array[Vector2i]:
	return umas.filter(func(celula: Vector2i) -> bool: return outras.has(celula))


func _tampadas(celulas: Array[Vector2i]) -> Array[String]:
	var tampadas: Array[String] = []
	for peca in arvore.get_nodes_in_group("na_frente_da_parede"):
		var caixa: Rect2 = peca.caixa_na_frente()
		if celulas.any(func(celula: Vector2i) -> bool:
				return caixa.intersects(Rect2(Vector2(celula * 16), Vector2(16, 16)).grow(-BORDA_VAZIA))):
			tampadas.append(String(peca.name))
	return tampadas


func _pecas_cortadas(colunas: Array[Vector2i]) -> Array[String]:
	var cortadas: Array[String] = []
	for enfeite: Decoracao in arvore.get_nodes_in_group("enfeite_torre"):
		if not PECAS_PENDURADAS.has(enfeite.tipo):
			continue
		var caixa := enfeite.caixa_enfeite()
		if colunas.any(func(celula: Vector2i) -> bool: return caixa.intersects(Rect2(Vector2(celula * 16), Vector2(16, 16)))):
			cortadas.append(String(enfeite.name))
	return cortadas


## O patio da fase 6 tem o proprio chao: horizonte e teto de chuva aparecem por cima dele, e embaixo (nos
## tanques vazios) fica a parede de pedra.
func _claustro_com_nuvens() -> void:
	print("-- fundo: claustro com horizonte e nuvens de chuva")
	Game.room_goto("fase5")
	await mundo.wait_level()
	await comandos.frames(3)
	var fundo: FundoFase = mundo.node("Fundo")
	for nome: String in ["Horizonte", "Nuvens"]:
		var camada: TileMapLayer = fundo.get_node(nome)
		var usado := camada.get_used_rect()
		var pe := camada.position.y + usado.end.y * 16.0
		verifica.check(usado.has_area() and pe > 0.0 and pe <= fundo.chao_do_patio,
			"%s do claustro acima do chao do patio (pe em y %.0f, chao em %.0f)" % [nome, pe, fundo.chao_do_patio])
