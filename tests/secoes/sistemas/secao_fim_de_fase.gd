class_name SecaoFimDeFase
extends RefCounted
## Pecas novas do fim de fase e da torre: tocha de parede, placa, estrada e paisagem que muda.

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
	_paisagem_vira_a_torre()
	await _poco_alto()
	await _tocha_de_parede()
	await _parallax_da_torre()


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


func _pedra_misturada() -> void:
	print("-- fase 3: a pedra da torre entra misturada, bloco a bloco")
	Game.room_goto("fase3")
	await mundo.wait_level()
	var grama: TileMapLayer = mundo.node("Terreno")
	var pedra: TileMapLayer = mundo.node("TerrenoSeguinte")
	var colunas := {}
	for c in pedra.get_used_cells():
		colunas[c.x] = true
	var tem_grama := {}
	for g in grama.get_used_cells():
		tem_grama[g.x] = true
	# coluna so de pedra com grama na seguinte = pilar de pedra solto no meio da grama
	var pilares := colunas.keys().filter(func(x): return not tem_grama.has(x) and tem_grama.has(x + 1))
	var mistas := colunas.keys().filter(func(x): return tem_grama.has(x))
	verifica.check(colunas.size() > 0 and pilares.is_empty() and mistas.size() >= 4,
		"pedra e grama misturadas bloco a bloco (%d colunas mistas), sem pilar de pedra solto (%s)" % [mistas.size(), pilares])
	var c0: Vector2i = pedra.get_used_cells()[0]
	verifica.check(Solids.hits(Solids.snapshot(arvore), Rect2(c0.x * 16 + 4, c0.y * 16 + 4, 8, 8)), "os blocos de pedra misturados sao solidos")


func _paisagem_vira_a_torre() -> void:
	print("-- fase 4: no fim da arena a paisagem vira a parede da torre")
	var par3: Node = mundo.node("Parallax")
	verifica.check(par3.tema == 13 and par3.tema_seguinte == 5, "arena do brejo -> base da torre")
	par3.progresso_tema = 1.0
	verifica.check(par3.luz_ambiente().is_equal_approx(Color(0.66, 0.62, 0.8)),
		"com a paisagem mudada toda, a luz e a do corredor da torre (%s)" % [par3.luz_ambiente()])
	par3.progresso_tema = 0.0


func _poco_alto() -> void:
	print("-- fase 8 (poco alto): luz da placa e paisagem que muda")
	Game.room_goto("fase8")
	await mundo.wait_level()
	for i in 200:
		await comandos.frames(1)
		if mundo.player().corpo.player_state == "alive":
			break
	await comandos.frames(5)
	var par: Node = mundo.node("Parallax")
	verifica.check(par.transicao == 300.0 and par.progresso_tema == 0.0,
		"comeca no proprio tema (progresso %.2f, transicao %.0f)" % [par.progresso_tema, par.transicao])
	_saida_fase8 = mundo.node("Itens/Saida")
	mundo.reset_player(_saida_fase8.position + Vector2(-24, 0))
	await comandos.frames(40)
	verifica.check(par.progresso_tema == 1.0, "parado na placa a paisagem ja mudou toda (%.2f)" % par.progresso_tema)
	# a placa da fase 9 fica escondida atras do portao: quem ilumina a saida e o portao do topo
	var portao_luz: Node2D = mundo.node("Mecanicas/PortaoTopo")
	var luz_placa := (mundo.node("Luz").coletar() as Array).any(func(l): return l[0] == _saida_fase8.global_position + Vector2(0, -16))
	verifica.check(_saida_fase8.invisivel and _saida_fase8.is_in_group("exit") and not _saida_fase8.is_in_group("luz") and not luz_placa
		and portao_luz.is_in_group("luz") and not (portao_luz.luzes() as Array).is_empty(),
		"na fase escura a placa invisivel nao acende: a luz da saida e a do portao do topo")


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


func _parallax_da_torre() -> void:
	print("-- torre: o parallax nao tem mais tochas, so janelas")
	Game.room_goto("fase6")
	await mundo.wait_level()
	var par6: Node = mundo.node("Parallax")
	verifica.check(par6.cenario == 1 and (par6.luzes() as Array).all(func(l): return l[1] == 44.0),
		"luzes do parallax da torre: so janelas (%d)" % (par6.luzes() as Array).size())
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
