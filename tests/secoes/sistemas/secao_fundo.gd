class_name SecaoFundo
extends RefCounted
## Cenario de fundo (pedido 2026-12-21): nenhum parallax no jogo; tudo em TileMapLayer parado no nivel,
## com o ceu pela fase e as nuvens pelo clima dela.

const SUFIXOS_DE_CODIGO: Array[String] = ["gd", "tscn"]
const FAIXA := Vector2i(0, 120)
const ALTO := 30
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
