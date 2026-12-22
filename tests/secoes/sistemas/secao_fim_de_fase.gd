class_name SecaoFimDeFase
extends RefCounted
## Pecas novas do fim de fase e da torre: tocha de parede, placa, estrada e fundo da torre.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _saida_fase8: Node2D


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre


func rodar() -> void:
	_arte_nova()
	await _estrada_no_tutorial()
	await _pedra_misturada()
	await _poco_alto()
	await _tocha_de_parede()
	await _luz_das_janelas_da_torre()


func _arte_nova() -> void:
	print("-- arte nova: placa, estrada e tocha")
	var spr = load("res://scripts/nucleo/sprites.gd")
	var seta: Texture2D = spr.art("seta")
	verifica.check(seta != null and seta.get_width() == 320 and seta.get_height() == 24, "seta.png: 16 quadros de 20x24")
	if seta != null:
		var formas := _silhuetas(seta.get_image())
		verifica.check(formas >= 12, "a placa balanca: %d silhuetas diferentes em 16 quadros" % formas)
	verifica.check(spr.art("cenario/estrada") != null and spr.art("cenario/estrada").get_size() == Vector2(64, 16),
		"cenario/estrada.png: 4 blocos de 16x16")
	verifica.check(spr.art_size("cenario/tocha_parede", 16) == Vector2(8, 16), "tocha de parede: 16 quadros de 8x16")


func _estrada_no_tutorial() -> void:
	var spr = load("res://scripts/nucleo/sprites.gd")
	print("-- tutorial: estrada no fim, sem tufos nela")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await mundo.wait_level()
	await comandos.frames(3)  # (call_deferred do ambiente e da limpeza)
	var chao: TileMapLayer = mundo.node("ChaoSeguinte")
	var src := chao.tile_set.get_source(0) as TileSetAtlasSource
	var celulas := chao.get_used_cells()
	verifica.check(src != null and src.texture == spr.art("cenario/estrada") and celulas.size() > 0
		and celulas.all(func(c): return chao.get_cell_atlas_coords(c).y == 0 and chao.get_cell_atlas_coords(c).x < 4),
		"a camada ChaoSeguinte vira estrada de terra batida (%d blocos)" % celulas.size())
	var cobertos := {}
	for c in celulas:
		cobertos[c] = true
	var tufos := (mundo.node("Ambiente") as Ambiente).detalhes.lista.filter(func(d):
		return str(d[1]) in ["tufo", "flor"] and cobertos.has(Vector2i(floori(d[0].x / 16.0), floori((d[0].y + 8.0) / 16.0))))
	verifica.check(tufos.is_empty(), "nenhum tufo nem florzinha em cima da estrada (%d)" % tufos.size())


## Pedido 2026-12-13 (transicao da entrada da torre): o fim do brejo e so lama, sem lajes de
## pedra salpicadas (a pedra comeca inteira na soleira da fachada, no comeco da fase4).
func _pedra_misturada() -> void:
	print("-- fase 3: o fim do brejo e so lama (sem tijolos salpicados)")
	Game.room_goto("fase3")
	await mundo.wait_level()
	var pedra: TileMapLayer = mundo.node("TerrenoSeguinte")
	var blocos := 0 if pedra == null else pedra.get_used_cells().size()
	verifica.check(blocos == 0, "sem blocos de pedra salpicados na lama do fim do brejo (%d)" % blocos)


func _poco_alto() -> void:
	print("-- fase 8 (poco alto): luz do portao e fundo so de parede")
	Game.room_goto("fase8")
	await mundo.wait_level()
	for i in 200:
		await comandos.frames(1)
		if mundo.player().corpo.player_state == "alive":
			break
	await comandos.frames(5)
	_saida_fase8 = mundo.node("Itens/Saida")
	mundo.reset_player(_saida_fase8.position + Vector2(-110, 0))
	await comandos.frames(40)
	# pedido 2026-12-13: dentro da torre so a parede de fundo; o terraco nao aparece antes da saida
	var fundo: FundoFase = mundo.node("Fundo")
	verifica.check(fundo.por_dentro() and not fundo.has_node("Ceu"), "junto da saida do topo o fundo continua a parede da torre")
	# o portao de ferro (pedido 2026-12-22) ja mostra a saida: a placa se esconde e o cadeado brilha no escuro
	var cadeado: Vector2 = mundo.node("Mecanicas/PortaoDeFerro").global_position + PortaoDeFerro.CADEADO
	var luz_do_cadeado := (mundo.node("Luz").coletar() as Array).any(func(l): return l[0] == cadeado)
	verifica.check(_saida_fase8.invisivel and _saida_fase8.is_in_group("exit") and luz_do_cadeado,
		"na fase escura o cadeado do portao brilha")


func _tocha_de_parede() -> void:
	print("-- tocha de parede")
	var tocha: Node2D = load("res://scenes/decoracao.tscn").instantiate() if ResourceLoader.exists("res://scenes/decoracao.tscn") else null
	if tocha == null:
		tocha = Node2D.new()
		tocha.set_script(load("res://scripts/cenario/decoracao.gd"))
	tocha.tipo = TipoDecoracao.TOCHA
	tocha.position = _saida_fase8.position + Vector2(-40, -40)
	arvore.current_scene.add_child(tocha)
	await comandos.frames(2)
	var lt: Array = tocha.luzes()
	verifica.check(tocha.is_in_group("luz") and lt.size() == 1 and lt[0][0] == tocha.global_position + Vector2(0, -9)
		and lt[0][1] >= 60.0 and lt[0][4] == true, "a tocha de parede da 1 luz quente acima da cuia")
	tocha.queue_free()


func _luz_das_janelas_da_torre() -> void:
	print("-- torre: a luz do fundo e so a das janelas")
	Game.room_goto("fase6")
	await mundo.wait_level()
	await comandos.frames(3)
	var fundo: FundoFase = mundo.node("Fundo")
	var luzes := fundo.luzes()
	verifica.check(not luzes.is_empty() and luzes.all(func(l: Array) -> bool: return l[1] == FundoFase.LUZ_JANELA_RAIO),
		"luzes do fundo da torre: so janelas (%d)" % luzes.size())
	Game.go_to_menu()
	await mundo.wait_room("menu")


## Quantas silhuetas (pixels opacos) diferentes os 16 quadros de 20x24 da seta tem.
func _silhuetas(img: Image) -> int:
	var formas := {}
	for q in 16:
		formas[_silhueta_do_quadro(img, q)] = true
	return formas.size()


func _silhueta_do_quadro(img: Image, q: int) -> PackedByteArray:
	var bits := PackedByteArray()
	for y in 24:
		for x in 20:
			bits.append(1 if img.get_pixel(q * 20 + x, y).a > 0.5 else 0)
	return bits
