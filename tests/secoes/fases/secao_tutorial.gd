class_name SecaoTutorial
extends RefCounted
## Tutorial (fazenda): placas, cenario, parallax, luz, arte do pato, pulos, degraus e feno.
## O resto da fazenda longa fica em SecaoFazendaLonga.

const CeleiroFundo := preload("res://scripts/cenario/parallax/celeiro_fundo.gd")
const VistaParallax := preload("res://scripts/cenario/parallax/vista_parallax.gd")

## Comandos, teclas e pecas da solucao que nenhuma placa ou bicho da fazenda pode dizer.
const PALAVRAS_DE_RESPOSTA: Array[String] = ["PEGAR", "EMPURR", "LEVANT", "CARREG", "ARREMESS", "PUL",
	"CAIXA", "FENO", "COLO", "SEGURE", "APERTE", "BAIXO", "CIMA", "TECLA", "BOTÃO", "PISE", "MERGULH"]

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _fazenda_longa: SecaoFazendaLonga


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre
	_fazenda_longa = SecaoFazendaLonga.new(contexto)


func rodar() -> void:
	await _carrega_a_fazenda()
	_pecas_na_escala_do_pato()
	_parallax_sombra_e_luz()
	_tileset_de_grama()
	await _arte_nova_do_pato()
	await _placa_de_dica()
	await _pulos_no_murinho()
	await _penhasco_e_degraus()
	await _feno_no_paredao()
	await _fazenda_longa.rodar()
	await _saida_libera_a_fase1()


func _carrega_a_fazenda() -> void:
	print("-- tutorial (fazenda)")
	Game.play_level(0)
	await mundo.wait_level()
	verifica.check(Game.estado.current_level_name == "tutorial", "JOGAR comeca pelo tutorial")
	verifica.check(Game.partida.total_collectibles == 6, "fazenda com 6 flores (veio %d)" % Game.partida.total_collectibles)
	verifica.check(Game.sala.room_width == 3264, "fazenda um terco mais curta que os 5120 de antes (%d px)" % Game.sala.room_width)
	var placas := arvore.get_nodes_in_group("dica")
	verifica.check(placas.size() == 2, "so as 2 placas de historia, nenhuma de instrucao (%d)" % placas.size())
	var de_historia := placas.filter(func(d): return "REI GAVIÃO" in d.texto or "FAZENDA" in d.texto)
	verifica.check(de_historia.size() >= 2, "algumas placas contam a historia (%d)" % de_historia.size())
	verifica.check(placas.all(func(d): return not ("CHAVE" in d.texto or "PORTA" in d.texto)),
		"a fazenda nao fala de chave nem de porta (isso e so da torre)")
	var cena0 := arvore.current_scene
	var sem_torre := true
	for n in cena0.find_children("*", "Node2D", true, false):
		var sp: String = n.scene_file_path
		if sp.ends_with("placa.tscn") or sp.ends_with("porta.tscn") or sp.ends_with("chave.tscn"):
			sem_torre = false
	verifica.check(sem_torre, "fazenda sem placa de pressao, porta ou chave")
	_descoberta_sem_resposta()
	var placas_do_jogo := {}
	for fase: Dictionary in Game.fases.lista.slice(1):
		placas_do_jogo[fase["id"]] = _placas_da_cena(fase["id"])
	verifica.check(placas_do_jogo.values().reduce(func(a, b): return a + b) <= 3,
		"no maximo 3 placas nas outras nove fases (%s)" % [placas_do_jogo])


## Pedido 2026-12-21: sem a aguia (ela so aparece da torre em diante) e nenhum texto da fase
## entrega tecla, comando ou solucao.
func _descoberta_sem_resposta() -> void:
	var aguias := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool:
		return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(aguias.is_empty() and Game.legendas.atual().is_empty(), "sem aguia e sem texto que abre sozinho")
	var textos: Array[String] = []
	for placa: Node in arvore.get_nodes_in_group("dica"):
		textos.append(placa.texto)
	for bicho: Node in arvore.get_nodes_in_group("falante"):
		textos.append_array(bicho.falas)
	var entregam := textos.filter(func(texto: String) -> bool:
		return PALAVRAS_DE_RESPOSTA.any(func(palavra: String) -> bool: return palavra in texto))
	verifica.check(textos.size() >= 10 and entregam.is_empty(), "nenhum texto entrega a solucao (%s)" % [entregam])


func _placas_da_cena(id: String) -> int:
	var estado: SceneState = load("res://scenes/%s.tscn" % id).get_state()
	var placas := 0
	for i in estado.get_node_count():
		var cena := estado.get_node_instance(i)
		if cena != null and cena.resource_path.ends_with("dica.tscn"):
			placas += 1
	return placas


func _pecas_na_escala_do_pato() -> void:
	print("-- cenario na escala do pato, parallax e luz (ceu aberto)")
	var spr = load("res://scripts/nucleo/sprites.gd")
	for peca in ["cenario/arvore_copa", "cenario/arvore_tronco", "cenario/arvore_jovem_copa",
			"cenario/arbusto", "cenario/cerca", "cenario/celeiro", "cenario/moinho_corpo",
			"cenario/moinho_pas", "fundo/montanhas", "fundo/colinas_longe", "fundo/colinas_perto",
			"fundo/torre_longe", "fundo/torre_media", "fundo/torre_perto", "fundo/parede",
			"fundo/janela", "fundo/tocha", "fundo/coluna", "fundo/sol", "fundo/lua"]:
		var tex: Texture2D = spr.art(peca)
		verifica.check(tex != null and tex.get_width() > 0 and tex.get_height() > 0,
			"%s existe (16x16, 1 pixel do arquivo = 1 pixel do jogo)" % peca)
	# o pato e pequeno e o cenario e grande: alturas em "patos" (16 px)
	verifica.check(spr.art_size("cenario/arvore_copa").y >= 16.0 * 6.0, "arvore tem 6 patos ou mais de altura")
	verifica.check(spr.art_size("cenario/celeiro").y >= 16.0 * 6.0, "celeiro tem 6 patos ou mais de altura")
	verifica.check(spr.art_size("cenario/moinho_corpo").y >= 16.0 * 7.0, "moinho tem 7 patos ou mais de altura")
	verifica.check(spr.art_size("cenario/cerca", 3) == Vector2(16, 24), "cerca: 1 bloco de largura e 1,5 pato de altura")


func _parallax_sombra_e_luz() -> void:
	var par0: Node = mundo.node("Parallax")
	verifica.check(par0.hora == 0 and par0.cenario == 0, "tutorial: manha, ceu aberto")
	verifica.check(mundo.node("Sombras") != null and mundo.node("Luz") != null, "fase cria as sombras e a luz")
	verifica.check(mundo.node("Luz").ambiente() == Color.WHITE and not mundo.node("Luz").get_child(0).visible,
		"de dia a luz ambiente e branca e a pelicula fica desligada")
	verifica.check(not par0.usa_luzes() and par0.luzes().is_empty(), "ao ar livre nao ha fontes de luz")
	verifica.check(mundo.player().is_in_group("sombra"), "o pato faz sombra")
	var som: Node2D = mundo.node("Sombras")
	som._snap = load("res://scripts/nucleo/solids.gd").snapshot(arvore)
	var chao_y: float = som.chao_abaixo(mundo.player().position.x, mundo.player().position.y - 2.0, [mundo.player()])
	verifica.check(absf(chao_y - mundo.player().position.y) <= 1.0, "sombra do pato cai no chao embaixo dele (y %.0f)" % chao_y)
	verifica.check(som.chao_abaixo(mundo.player().position.x, mundo.player().position.y - 300.0, []) < 0.0,
		"muito alto nao ha sombra")
	var decos := arvore.get_nodes_in_group("sombra_cenario")
	verifica.check(decos.size() >= 4, "arvores, moinho e arbustos fazem sombra no chao (%d)" % decos.size())
	# o celeiro do tutorial e de fundo (parallax), pontual, num trecho limpo da fase
	verifica.check(arvore.current_scene.get_node_or_null("Decoracao/Celeiro") == null,"tutorial sem celeiro no plano do jogo")
	var cel: Array = par0.celeiro_lugar()
	verifica.check(cel.size() == 2 and cel[0] > 0.0 and cel[0] < float(Game.sala.room_width),
		"tutorial ganha o celeiro de fundo no parallax (%s)" % [cel])
	verifica.check(CeleiroFundo.na_arena(500.0, 100.0, [[550.0, 700.0]])
		and not CeleiroFundo.na_arena(300.0, 100.0, [[550.0, 700.0]]),
		"celeiro de fundo nunca aparece com a camera presa na arena do chefe")
	var faixa: Rect2 = mundo.node("Decoracao/Moinho").sombra_chao()
	verifica.check(faixa.size.x > 40.0 and faixa.get_center().x > mundo.node("Decoracao/Moinho").position.x,
		"sombra do moinho cai para a direita (luz da esquerda)")
	verifica.check(_nos_de_parallax().is_empty(), "nenhuma cena usa no de parallax (%s)" % [_nos_de_parallax()])
	_cenario_preso_ao_nivel()


## Pedido 2026-12-21: montes, marcos e torre sao Sprite2D parados no nivel; so o ceu acompanha a tela,
## e o que as nuvens fazem e uma escolha por fase.
func _cenario_preso_ao_nivel() -> void:
	var fixo: Node2D = mundo.node("Parallax/CenarioFixo")
	var sprites := fixo.find_children("*", "Sprite2D", false, false)
	verifica.check(sprites.size() >= 4 and fixo.global_position == Vector2.ZERO, "cenario em Sprite2D no nivel (%d)" % sprites.size())
	var marcos := sprites.filter(func(s: Sprite2D) -> bool: return s.texture.resource_path.ends_with("marco_fazenda.png"))
	verifica.check(marcos.size() >= 2 and marcos.size() <= 4, "o moinho do fundo aparece de vez em quando, nao em toda tela (%d)" % marcos.size())
	var vista := VistaParallax.new(null, 1000.0, 100.0, Vector2(384, 216), Vector2(3264, 352), 0.0)
	var andou := VistaParallax.new(null, 1064.0, 60.0, Vector2(384, 216), Vector2(3264, 352), 0.0)
	verifica.check(vista.base_da_camada(0.0) - 100.0 == andou.base_da_camada(0.0) - 60.0, "o ceu e medido pela tela")
	verifica.check(vista.inicio_da_tira(420.0) - 1000.0 == andou.inicio_da_tira(420.0) - 1064.0
		and vista.inicio_da_tira(420.0, 0.0, 1.0) == andou.inicio_da_tira(420.0, 0.0, 1.0),
		"nuvens: fixas na tela (fator 0) ou presas ao nivel (fator 1)")
	vista.prender_ao_nivel(312.0, 0.0)
	andou.prender_ao_nivel(312.0, 0.0)
	verifica.check(vista.base_da_camada(54.0) == 258.0 and andou.base_da_camada(54.0) == 258.0, "o resto e medido pelo nivel")


## Cenas com ParallaxBackground, ParallaxLayer ou Parallax2D.
func _nos_de_parallax() -> Array[String]:
	var achadas: Array[String] = []
	for arquivo in ResourceLoader.list_directory("res://scenes"):
		if not arquivo.ends_with(".tscn"):
			continue
		var estado: SceneState = load("res://scenes/" + arquivo).get_state()
		for i in estado.get_node_count():
			if String(estado.get_node_type(i)).begins_with("Parallax"):
				achadas.append(arquivo)
	return achadas


func _tileset_de_grama() -> void:
	print("-- tileset de grama novo (auto-tile com variacoes)")
	var terreno: TileMapLayer = mundo.node("Terreno")
	var used := {}
	for c in terreno.get_used_cells():
		var a := terreno.get_cell_atlas_coords(c)
		used[a.y * 4 + a.x] = true
	verifica.check(used.has(5) and (used.has(16) or used.has(17) or used.has(18) or used.has(19)),
		"topos com variacoes (%s)" % [used.keys()])
	verifica.check(used.has(20) or used.has(21) or used.has(22) or used.has(23), "terra com variacoes")
	verifica.check(used.has(11) or used.has(24), "canto interno no pe dos degraus")


func _arte_nova_do_pato() -> void:
	print("-- arte nova do pato (parado, pulo: subida, apice, queda)")
	mundo.reset_player(Vector2(150, 304))
	await comandos.frames(5)
	var art: AnimatedSprite2D = mundo.player().get_node("Arte")
	verifica.check(art.visible and art.animation == "idle", "parado: arte nova")
	var anims := {}
	comandos.key_event(KEY_SPACE, true)
	for i in 70:
		await comandos.frames(1)
		if i == 2:
			comandos.key_event(KEY_SPACE, false)
		anims[mundo.player().arte.anim] = art.visible
	verifica.check(anims.has("jump") and anims.has("apex") and anims.has("fall"),
		"um pulo passa por subida, apice e queda (%s)" % [anims.keys()])
	verifica.check(anims.values().all(func(v): return v), "todas com a arte nova")
	# cada tira do pato (ART_ANIMS, EXTRA_ANIMS e o mergulho) existe e entrou no sprite com 16
	# quadros: sem o PNG a animacao some calada e o pato usa a reserva
	var tiras: Dictionary = ArtePato.ART_ANIMS.duplicate()
	tiras.merge(ArtePato.EXTRA_ANIMS)
	tiras["dive"] = ArtePato.DIVE_ANIM
	for k: String in tiras:
		var png: String = tiras[k][0]
		verifica.check(ResourceLoader.exists(png), "pato/%s: %s existe" % [k, png.get_file()])
		verifica.check(art.sprite_frames.has_animation(k) and art.sprite_frames.get_frame_count(k) == 16,
			"pato/%s registrada no sprite com 16 quadros" % k)
	mundo.reset_player(Vector2(150, 304))
	await comandos.frames(5)
	mundo.player().dano.tomar_dano(140.0)
	await comandos.frames(2)
	verifica.check(art.visible and art.animation == "hurt", "dano: arte nova")
	await comandos.frames(40)


func _placa_de_dica() -> void:
	print("-- placa: setinha perto, CIMA abre e fecha o texto")
	var dica2: Node = mundo.node("Dicas/Dica1")
	mundo.reset_player(Vector2(160, 304))
	await comandos.frames(20)
	verifica.check(not dica2.perto and not dica2.is_showing(), "longe da placa nada aparece")
	mundo.reset_player(Vector2(128, 304))
	await comandos.frames(20)
	verifica.check(dica2.perto and not dica2.is_showing() and dica2._icone_t > 0.0,
		"bem perto aparece so a setinha de ler (o texto nao abre sozinho)")
	await comandos.press_key(KEY_UP)
	await comandos.frames(20)
	verifica.check(dica2.aberta and dica2.is_showing(), "CIMA abre o texto da placa")
	verifica.check(MolduraCaixa.tema_da_cena(arvore) == MolduraCaixa.MADEIRA, "na fazenda a caixa de texto e de madeira")
	verifica.check(mundo.player().arte.sprite.animation != "look_up", "perto da placa CIMA nao vira olhar")
	await comandos.frames(120)
	verifica.check(dica2._letras >= 1.0 and int(dica2._letras) == MaquinaEscrever.total_letras(dica2._lines()),
		"o texto e escrito letra a letra ate o fim (%d)" % int(dica2._letras))
	await comandos.press_key(KEY_UP)
	await comandos.frames(20)
	verifica.check(not dica2.aberta and not dica2.is_showing(), "CIMA de novo fecha")
	await comandos.press_key(KEY_UP)
	await comandos.frames(10)
	mundo.reset_player(Vector2(200, 304))
	await comandos.frames(2)
	verifica.check(not dica2.perto and not dica2.aberta and dica2._icone_t == 0.0, "se afastar fecha a placa e apaga a setinha")
	await comandos.frames(20)
	verifica.check(not dica2.is_showing(), "o balao some depois de se afastar")


func _pulos_no_murinho() -> void:
	# murinho de 1 tile: um pulo simples basta (o pulo simples sobe ate 30 px)
	mundo.reset_player(Vector2(290, 304))
	await comandos.play(45, [KEY_RIGHT], {2: KEY_SPACE})
	verifica.check(mundo.player().position.x > 352.0, "pulo simples passa o murinho (x=%.0f)" % mundo.player().position.x)

	# muro de 3 tiles: pulo simples nao passa, pulo duplo sim
	mundo.reset_player(Vector2(380, 304))
	await comandos.play(60, [KEY_RIGHT], {2: KEY_SPACE})
	verifica.check(mundo.player().position.x < 416.0, "pulo simples nao sobe 3 tiles (x=%.0f)" % mundo.player().position.x)
	mundo.reset_player(Vector2(380, 304))
	await comandos.double_jump_right(60)
	verifica.check(mundo.player().position.y == 256.0 and mundo.player().position.x > 416.0,
		"pulo duplo sobe 3 tiles (%s)" % [mundo.player().position])


## Pedido 2026-12-13: sem escalada. O penhasco tem degraus (3, 2 e 3 blocos, de 2 colunas) no lugar do cipo.
func _penhasco_e_degraus() -> void:
	verifica.check(arvore.get_nodes_in_group("escalavel").is_empty() and not "climbing" in mundo.player().corpo,
		"sem cipo nem escalada")
	mundo.reset_player(Vector2(760, 176))
	await comandos.play(90, [KEY_RIGHT])
	await comandos.frames(10)
	verifica.check(mundo.player().position.y == 304.0 and Game.partida.player_lives == Game.partida.max_lives,
		"desce o penhasco pelos degraus sem dano (y=%.0f)" % mundo.player().position.y)


func _feno_no_paredao() -> void:
	# paredao de 4 tiles: so com o feno (o pulo duplo sobe ate 60 px)
	var feno: Node2D = mundo.node("Itens/Feno1")
	mundo.reset_player(Vector2(950, 304))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 246.0, "sem o feno, pulo duplo nao sobe o paredao (y=%.0f)" % mundo.player().position.y)
	mundo.reset_player(Vector2(842, 304))  # (logo depois do degrau de baixo do penhasco)
	await comandos.play(160, [KEY_RIGHT])
	verifica.check(absf(feno.position.x - 968.0) < 1.0, "feno empurrado ate o paredao (x=%.0f)" % feno.position.x)
	mundo.reset_player(Vector2(968, 288))  # em cima do feno
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 240.0 and mundo.player().position.x > 976.0,
		"com o feno, sobe o paredao (%s)" % [mundo.player().position])


func _saida_libera_a_fase1() -> void:
	# saida: conclui, salva e libera a fase 2
	verifica.check(is_instance_valid(mundo.node("Entidades/Raposa1")), "raposa no meio da fazenda")
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete", "saida conclui o tutorial")
	verifica.check(Game.progresso.unlocked_count == 2 and Game.progresso.best.has("tutorial"), "fase 1 liberada e recorde salvo")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "tela de conclusao oferece PRÓXIMA FASE")
	# pedido 2026-12-13: os botoes ficam lado a lado, entao DIREITA/ESQUERDA mudam a selecao
	var sel0 := Game.estado.ui_selection
	await comandos.press_key(KEY_RIGHT)
	var sel_dir := Game.estado.ui_selection
	await comandos.press_key(KEY_LEFT)
	verifica.check(sel_dir == sel0 + 1 and Game.estado.ui_selection == sel0,
		"fim de fase: direita e esquerda andam pelos botoes")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
