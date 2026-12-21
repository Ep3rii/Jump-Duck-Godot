class_name SecaoAbasEAlbum
extends RefCounted
## Menus do pedido de 2026-12-21: OPCOES em abas, ALBUM DO PATO, a contagem do fim de fase e os
## botoes sem se encostar nessas telas.

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	Game.go_to_menu()
	await mundo.wait_room("menu")
	await _abas_com_as_setas()
	_abas_com_clique()
	await _album_pelo_mapa()
	_vao_nas_telas_novas()
	_contagem_do_resultado()
	Game.estado.abrir("main")


func _selecionado() -> Dictionary:
	return Game.layout_menus.atual()[Game.estado.ui_selection]


func _abas_com_as_setas() -> void:
	print("-- opcoes em abas")
	Game.acoes_menu.executar("OPÇÕES")
	verifica.check(_selecionado()["label"] == "TELA" and _selecionado().has("aba"), "OPÇÕES abre na aba TELA, com ela selecionada")
	await comandos.press_key(KEY_RIGHT)
	verifica.check(_selecionado()["label"] == "SOM" and Game.layout_menus.atual()[4]["label"] == "MÚSICA", "direita: aba SOM")
	await comandos.press_key(KEY_DOWN)
	var antes := Game.config.music_volume
	await comandos.press_key(KEY_LEFT)
	verifica.check(_selecionado()["label"] == "MÚSICA" and Game.config.music_volume == antes - 1,
		"baixo desce para a linha, e nela esquerda ajusta o volume")
	await comandos.press_key(KEY_RIGHT)
	await comandos.press_key(KEY_UP)
	verifica.check(_selecionado()["label"] == "SOM", "cima volta para a aba aberta (as fechadas nao param a selecao)")
	await comandos.press_key(KEY_RIGHT)
	verifica.check(Game.estado.game_state == "controls" and _selecionado()["label"] == "CONTROLES", "direita: aba CONTROLES")
	await comandos.press_key(KEY_RIGHT)
	verifica.check(Game.estado.game_state == "settings" and _selecionado()["label"] == "JOGO", "direita: aba JOGO")
	await comandos.press_key(KEY_RIGHT)
	verifica.check(_selecionado()["label"] == "TELA", "depois da ultima aba volta a primeira")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "main", "ESC sai das opcoes de qualquer aba")


func _abas_com_clique() -> void:
	Game.acoes_menu.executar("OPÇÕES")
	Game.acoes_menu.escolher(Game.layout_menus.atual()[LayoutOpcoes.ABA_JOGO])
	verifica.check(_selecionado()["label"] == "JOGO", "clicar numa aba abre ela")
	Game.acoes_menu.escolher(_selecionado())
	verifica.check(_selecionado()["label"] == "TREMOR", "confirmar a aba aberta desce para a primeira linha")
	Game.acoes_menu.voltar()


func _album_pelo_mapa() -> void:
	print("-- album do pato")
	var penas: Dictionary = Game.progresso.penas.duplicate()
	var chapeu: String = Game.progresso.chapeu
	Game.progresso.penas = {}
	Game.acoes_menu.executar("JOGAR")
	Game.acoes_menu.executar("ÁLBUM")
	verifica.check(Game.estado.game_state == "album" and Game.layout_menus.atual().size() == Chapeus.LISTA.size() + 2,
		"o mapa abre o ÁLBUM: sem chapeu, os 4 chapeus e VOLTAR")
	await comandos.press_key(KEY_RIGHT)
	await comandos.press_key(KEY_ENTER)
	verifica.check(_selecionado()["chapeu"] == Chapeus.EXPLORADOR and Game.progresso.chapeu_vestido().is_empty(),
		"chapeu que falta ganhar nao se veste")
	for f: Dictionary in Game.fases.lista:
		Game.progresso.penas[f["id"]] = true
	await comandos.press_key(KEY_ENTER)
	verifica.check(Game.progresso.chapeu_vestido() == Chapeus.EXPLORADOR, "com todas as penas, ENTER veste o chapeu")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "levels" and _selecionado()["label"] == "ÁLBUM", "ESC volta ao mapa, em cima do ÁLBUM")
	Game.progresso.penas = penas
	Game.progresso.chapeu = chapeu
	Game.progresso.salvar()


func _vao_nas_telas_novas() -> void:
	var telas := {"album": LayoutAlbum.botoes()}
	for i in LayoutOpcoes.NOMES.size():
		telas[LayoutOpcoes.NOMES[i]] = LayoutOpcoes.botoes(i)
	var apertados: Array = []
	for tela: String in telas:
		for r: Dictionary in telas[tela]:
			if r["x1"] < 4 or r["x2"] > 315 or r["y1"] < 4 or r["y2"] > 175:
				apertados.append("%s: %s fora da grade" % [tela, r["label"]])
		apertados.append_array(_encostados(tela, telas[tela]))
	verifica.check(apertados.is_empty(), "abas e album: botoes na grade e com 4 px de vao (%s)" % [apertados])


func _encostados(tela: String, botoes: Array) -> Array:
	var out := []
	for i in botoes.size():
		for j in range(i + 1, botoes.size()):
			var a: Dictionary = botoes[i]
			var b: Dictionary = botoes[j]
			var vao_x := maxf(b["x1"] - a["x2"], a["x1"] - b["x2"]) - 1.0
			var vao_y := maxf(b["y1"] - a["y2"], a["y1"] - b["y2"]) - 1.0
			if maxf(vao_x, vao_y) < 4.0:
				out.append("%s: %s x %s" % [tela, a["label"], b["label"]])
	return out


func _contagem_do_resultado() -> void:
	print("-- fim de fase: pontos contando um a um")
	var fim := ContagemResultado.ESTRELAS_MS
	verifica.check(not ContagemResultado.linha_visivel(0, 0) and ContagemResultado.linha_visivel(0, 400)
		and not ContagemResultado.linha_visivel(1, 400) and ContagemResultado.linha_visivel(2, fim),
		"tempo, flores e pontos aparecem um depois do outro")
	var meio := ContagemResultado.valor(0, 50, ContagemResultado.ESPERA_MS + int(ContagemResultado.CONTANDO_MS / 2.0))
	verifica.check(ContagemResultado.valor(0, 50, 0) == 0 and meio == 25 and ContagemResultado.valor(2, 100, fim) == 100,
		"os pontos contam do zero ate o valor certo")
	verifica.check(ContagemResultado.tempo_da_estrela(0, fim - 1) < 0 and ContagemResultado.tempo_da_estrela(0, fim) == 0
		and not ContagemResultado.terminou(3, fim) and ContagemResultado.terminou(3, fim + 3 * ContagemResultado.ENTRE_ESTRELAS_MS),
		"as estrelas acendem depois da contagem")
