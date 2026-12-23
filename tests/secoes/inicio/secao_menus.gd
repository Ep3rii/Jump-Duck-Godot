class_name SecaoMenus
extends RefCounted
## Menu principal com progresso: NOVO JOGO com confirmacao, FASES depois de zerar,
## OPÇÕES/CONTROLES/CRÉDITOS e CONTINUAR pela cutscene inicial.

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
	await _menu_com_progresso()
	await _novo_jogo_pede_confirmacao()
	_fases_depois_de_zerar()
	_mapa_abre_na_fase_atual()
	_final_pelo_mapa()
	_opcoes_e_controles()
	_vao_entre_botoes()
	await _continuar_abre_a_cutscene()


func _menu_com_progresso() -> void:
	print("-- menus")
	Game.go_to_menu()
	await mundo.wait_room("menu")
	verifica.check(not Game.estado.in_level and not arvore.paused, "menu: fora da fase e sem pausa")
	verifica.check(Game.audio.musica_atual == "menu", "o menu toca a musica do menu (%s)" % Game.audio.musica_atual)
	var sem_musica: Array = []
	for f: Dictionary in ListaFases.new().lista:
		var nome := ListaFases.musica_da_fase(f["id"])
		if nome.is_empty() or not ResourceLoader.exists(AudioJogo.caminho_da_musica(nome)):
			sem_musica.append(f["id"])
	verifica.check(sem_musica.is_empty(), "cada fase tem a sua musica gravada (sem: %s)" % [sem_musica])
	verifica.check(Game.audio.ambiente_atual.is_empty(), "no menu nao ha som ambiente (%s)" % Game.audio.ambiente_atual)
	var sem_ambiente: Array = []
	for f: Dictionary in ListaFases.new().lista:
		var amb := ListaFases.ambiente_da_fase(f["id"])
		if amb.is_empty() or not ResourceLoader.exists(AudioJogo.caminho_do_ambiente(amb)):
			sem_ambiente.append(f["id"])
	verifica.check(sem_ambiente.is_empty(), "cada fase tem o seu som ambiente gravado (sem: %s)" % [sem_ambiente])
	var Sfx := load("res://scripts/nucleo/sfx.gd")
	var sem_arquivo: Array = []
	for nome: String in Sfx.RECEITAS:
		if Sfx.get_stream(nome).resource_path != Sfx.caminho_do_efeito(nome):
			sem_arquivo.append(nome)
	verifica.check(sem_arquivo.is_empty(), "os efeitos vem dos WAV gravados (sintetizados: %s)" % [sem_arquivo])
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	verifica.check(labels == ["JOGAR", "OPÇÕES", "SAIR"],
		"menu principal so com JOGAR, OPÇÕES e SAIR, mesmo com progresso (%s)" % [labels])


func _novo_jogo_pede_confirmacao() -> void:
	# APAGAR PROGRESSO (em OPÇÕES) pede confirmacao; NAO (ou ESC) volta sem apagar nada
	Game.acoes_menu.executar("OPÇÕES")
	Game.acoes_menu.executar("APAGAR PROGRESSO")
	verifica.check(Game.estado.game_state == "confirmar_novo" and Game.estado.ui_selection == 0
		and Game.layout_menus.atual()[0]["label"] == "NÃO", "APAGAR PROGRESSO pergunta antes (NÃO selecionado)")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "settings" and Game.layout_menus.atual()[Game.estado.ui_selection]["label"] == "APAGAR PROGRESSO"
		and Game.progresso.tem_progresso(), "ESC: volta as opcoes, nada apagado")
	Game.acoes_menu.executar("APAGAR PROGRESSO")
	Game.acoes_menu.executar("NÃO")
	verifica.check(Game.estado.game_state == "settings" and Game.progresso.tem_progresso(), "NÃO: volta as opcoes, nada apagado")
	var best_salvo: Dictionary = Game.progresso.best.duplicate(true)
	var liberadas := Game.progresso.unlocked_count
	Game.acoes_menu.executar("APAGAR PROGRESSO")
	Game.acoes_menu.executar("SIM")
	verifica.check(not Game.progresso.tem_progresso() and not Game.progresso.zerado and Game.estado.game_state == "main",
		"SIM: progresso apagado e volta ao menu")
	var cfg_novo := ConfigFile.new()
	cfg_novo.load(Game.progresso.save_path)
	verifica.check(cfg_novo.get_value("progress", "unlocked", 0) == 1 and (cfg_novo.get_value("progress", "best", {}) as Dictionary).is_empty(),
		"o save tambem foi zerado")
	Game.progresso.best = best_salvo
	Game.progresso.unlocked_count = liberadas
	Game.progresso.salvar()


func _fases_depois_de_zerar() -> void:
	# FASES so depois de zerar o jogo
	Game.progresso.zerado = true
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	verifica.check(labels == ["JOGAR", "OPÇÕES", "SAIR"], "depois de zerar o principal continua com JOGAR (%s)" % [labels])
	# menu com folga (pedido 2026-12-13): pelo menos 6 px entre um botao e o outro, dentro da grade
	var principal: Array = Game.layout_menus.atual()
	var folga := principal.all(func(r): return r["y1"] >= 0 and r["y2"] <= 179)
	for i in range(1, principal.size()):
		folga = folga and principal[i]["y1"] >= principal[i - 1]["y2"] + 6
	verifica.check(folga, "menu principal: botoes em coluna com folga")
	Game.acoes_menu.executar("JOGAR")
	verifica.check(Game.estado.game_state == "levels", "JOGAR abre o mapa de fases")
	var icones: Texture2D = load("res://scripts/nucleo/sprites.gd").art(TelaFasesUi.ICONES)
	verifica.check(icones != null and icones.get_width() == 9 * (TelaFasesUi.ICONE_TRANCADA + 1) and icones.get_height() == 9
		and TelaFasesUi.icone_da_fase(3, true) == 3 and TelaFasesUi.icone_da_fase(3, false) == TelaFasesUi.ICONE_TRANCADA,
		"cada fase tem o seu icone de 9x9 na selecao (e o cadeado nas trancadas)")
	var lv: Array = Game.layout_menus.atual()
	var extra := 1 if OS.is_debug_build() else 0  # LABORATÓRIO
	verifica.check(lv.size() == Game.fases.lista.size() + 2 + extra and lv[0]["label"] == "TUTORIAL" and lv[-2]["label"] == "ÁLBUM",
		"lista de fases (+ laboratorio em debug) + ÁLBUM e VOLTAR")
	var pontos := PontosMapa.pontos()
	verifica.check(pontos.size() == ListaFases.new().lista.size()
		and Rect2(lv[0]["x1"], lv[0]["y1"], lv[0]["x2"] - lv[0]["x1"], lv[0]["y2"] - lv[0]["y1"]).has_point(pontos[0]),
		"FASES no mapa da aventura: cada fase e um marco no mapa (%d pontos)" % pontos.size())
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "main", "ESC na selecao volta ao menu")


func _mapa_abre_na_fase_atual() -> void:
	var lista_antes: Array = Game.fases.lista
	var liberadas_antes := Game.progresso.unlocked_count
	Game.fases.lista = ListaFases.new().lista
	for caso: Array in [[1, 0], [7, 6], [10, 9]]:
		Game.progresso.unlocked_count = caso[0]
		Game.acoes_menu.executar("JOGAR")
		verifica.check(Game.estado.ui_selection == caso[1], "%d fases liberadas: o mapa abre na fase %d (%d)" % [caso[0], caso[1] + 1, Game.estado.ui_selection + 1])
		Game.acoes_menu.voltar()
	Game.progresso.unlocked_count = liberadas_antes
	Game.fases.lista = lista_antes


## Quem saiu da vitoria do topo sem ver a cutscene final a encontra no mapa.
func _final_pelo_mapa() -> void:
	var antes := Game.progresso.final_concluido
	Game.acoes_menu.executar("JOGAR")
	Game.progresso.final_concluido = false
	verifica.check(_botao_do_mapa("VER O FINAL").is_empty(), "sem vencer o topo, o mapa nao fala do final")
	Game.progresso.final_concluido = true
	var final := _botao_do_mapa("VER O FINAL")
	verifica.check(not final.is_empty(), "depois de vencer o topo, VER O FINAL fica no mapa")
	var cruzados := Game.layout_menus.atual().filter(func(b: Dictionary) -> bool:
		return not final.is_empty() and b["label"] != final["label"] and _area(b).intersects(_area(final)))
	verifica.check(not final.is_empty() and cruzados.is_empty() and not _area(final).intersects(TelaFasesUi.LEGENDA),
		"sem cobrir outro botao nem a legenda (%s)" % [cruzados])
	Game.progresso.final_concluido = antes
	Game.acoes_menu.voltar()


func _botao_do_mapa(texto: String) -> Dictionary:
	for botao: Dictionary in Game.layout_menus.atual():
		if botao["label"] == texto:
			return botao
	return {}


func _area(botao: Dictionary) -> Rect2:
	return Rect2(botao["x1"], botao["y1"], botao["x2"] - botao["x1"], botao["y2"] - botao["y1"])


func _opcoes_e_controles() -> void:
	Game.acoes_menu.executar("OPÇÕES")
	verifica.check(Game.layout_menus.atual().map(func(r): return r["label"]) == ["TELA", "SOM", "CONTROLES", "JOGO",
		"MODO", "TAMANHO", "VOLTAR"], "OPÇÕES: as 4 abas e, na TELA, MODO, TAMANHO e VOLTAR")
	Game.acoes_menu.executar("CONTROLES")
	verifica.check(Game.estado.game_state == "controls", "CONTROLES abre pelas configuracoes")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "main", "ESC em controles sai das opcoes, como nas outras abas")
	Game.acoes_menu.executar("OPÇÕES")
	var music_before := Game.config.music_volume
	Game.config.ajustar(Configuracoes.LINHA_MUSICA, -1)
	verifica.check(Game.config.music_volume == music_before - 1, "volume da musica ajustavel")
	verifica.check(Game.config.sfx_volume == 8, "volume dos efeitos separado")
	Game.acoes_menu.executar("CRÉDITOS")
	verifica.check(Game.estado.game_state == "credits", "CRÉDITOS abre pelas opcoes")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "settings" and Game.layout_menus.atual()[Game.estado.ui_selection]["label"] == "CRÉDITOS",
		"ESC nos creditos volta as opcoes, na aba JOGO")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "main", "ESC nas opcoes volta ao menu")


func _continuar_abre_a_cutscene() -> void:
	# JOGAR abre o mapa; a primeira fase (indice 0, a fazenda) passa pela cutscene inicial
	Game.acoes_menu.executar("JOGAR")
	Game.acoes_menu.escolher(Game.layout_menus.atual()[0])
	await mundo.wait_room("cutscene_inicial")
	verifica.check(Game.estado.game_state == "cutscene" and not Game.estado.in_level, "JOGAR > fase 1 no mapa abre a cutscene inicial")
	await comandos.frames(10)
	arvore.current_scene.relogio.t = 1.0  # (so avanca depois de 0,5 s de cutscene)
	await mundo.pular_cutscene()
	await mundo.wait_level()
	verifica.check(Game.estado.in_level and Game.estado.current_level_name == ArquivosTeste.FIXTURE, "depois da cutscene entra na fase")
	Game.go_to_menu()
	await mundo.wait_room("menu")


## Pedido 2026-12-13: espacamento correto entre os botoes. Em toda tela, botoes que dividem
## colunas (uma faixa de x em comum) ficam a pelo menos 4 px um do outro, e lado a lado tambem.
func _vao_entre_botoes() -> void:
	var contexto := {"levels": ListaFases.new().lista, "liberadas": 1, "tem_progresso": true,
		"zerado": true, "proxima_fase": "fase1", "na_fase_final": false,
		"laboratorio": ListaFases.LABORATORIO, "debug": false}
	var apertados: Array = []
	for tela in ["main", "confirmar_novo", "credits", "controls", "settings", "pause", "complete", "gameover"]:
		var botoes := LayoutMenus.montar(tela, contexto)
		for i in botoes.size():
			for j in range(i + 1, botoes.size()):
				if _vao(botoes[i], botoes[j]) < 4.0:
					apertados.append("%s: %s x %s" % [tela, botoes[i]["label"], botoes[j]["label"]])
	verifica.check(apertados.is_empty(), "botoes com pelo menos 4 px de vao em todos os menus (%s)" % [apertados])


## Vao entre dois botoes: o maior dos vaos em x e em y (negativo = se sobrepoem).
func _vao(a: Dictionary, b: Dictionary) -> float:
	var vao_x := maxf(b["x1"] - a["x2"], a["x1"] - b["x2"]) - 1.0
	var vao_y := maxf(b["y1"] - a["y2"], a["y1"] - b["y2"]) - 1.0
	return maxf(vao_x, vao_y)
