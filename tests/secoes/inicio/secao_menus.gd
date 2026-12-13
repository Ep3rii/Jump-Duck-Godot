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
	_opcoes_e_controles()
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
	verifica.check(labels == ["CONTINUAR", "NOVO JOGO", "OPÇÕES", "SAIR"],
		"com progresso: CONTINUAR e NOVO JOGO, sem FASES antes de zerar (%s)" % [labels])


func _novo_jogo_pede_confirmacao() -> void:
	# NOVO JOGO pede confirmacao; NAO (ou ESC) volta sem apagar nada
	Game.acoes_menu.executar("NOVO JOGO")
	verifica.check(Game.estado.game_state == "confirmar_novo" and Game.estado.ui_selection == 0
		and Game.layout_menus.atual()[0]["label"] == "NÃO", "NOVO JOGO pergunta antes de apagar (NÃO selecionado)")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "main" and Game.estado.ui_selection == 1 and Game.progresso.tem_progresso(), "ESC: volta ao menu, nada apagado")
	Game.acoes_menu.executar("NOVO JOGO")
	Game.acoes_menu.executar("NÃO")
	verifica.check(Game.estado.game_state == "main" and Game.progresso.tem_progresso(), "NÃO: volta ao menu, nada apagado")
	var best_salvo: Dictionary = Game.progresso.best.duplicate(true)
	var liberadas := Game.progresso.unlocked_count
	Game.acoes_menu.executar("NOVO JOGO")
	Game.acoes_menu.executar("SIM")
	verifica.check(not Game.progresso.tem_progresso() and not Game.progresso.zerado, "SIM: progresso apagado")
	await mundo.wait_room("cutscene_inicial")
	verifica.check(Game.sala.room == "cutscene_inicial", "NOVO JOGO comeca pela cutscene inicial")
	var cfg_novo := ConfigFile.new()
	cfg_novo.load(Game.progresso.save_path)
	verifica.check(cfg_novo.get_value("progress", "unlocked", 0) == 1 and (cfg_novo.get_value("progress", "best", {}) as Dictionary).is_empty(),
		"o save tambem foi zerado")
	Game.go_to_menu()
	await mundo.wait_room("menu")
	Game.progresso.best = best_salvo
	Game.progresso.unlocked_count = liberadas
	Game.progresso.salvar()


func _fases_depois_de_zerar() -> void:
	# FASES so depois de zerar o jogo
	Game.progresso.zerado = true
	var labels := Game.layout_menus.atual().map(func(r): return r["label"])
	verifica.check(labels == ["CONTINUAR", "NOVO JOGO", "FASES", "OPÇÕES", "SAIR"], "depois de zerar aparece FASES (%s)" % [labels])
	# menu do MAPA DA AVENTURA (pedido 2026-12-13): os botoes do principal numa fileira na faixa
	# de baixo do mapa, sem sair da grade de 320x180 nem se encostar
	var principal: Array = Game.layout_menus.atual()
	var fileira := principal.all(func(r): return r["y1"] >= 150 and r["y2"] <= 179 and r["x1"] >= 0 and r["x2"] <= 319)
	for i in range(1, principal.size()):
		fileira = fileira and principal[i]["x1"] > principal[i - 1]["x2"]
	verifica.check(fileira, "menu principal: botoes em fileira na faixa de baixo do mapa")
	Game.acoes_menu.executar("FASES")
	verifica.check(Game.estado.game_state == "levels", "FASES abre a selecao")
	var icones: Texture2D = load("res://scripts/nucleo/sprites.gd").art(TelaFasesUi.ICONES)
	verifica.check(icones != null and icones.get_width() == 9 * (TelaFasesUi.ICONE_TRANCADA + 1) and icones.get_height() == 9
		and TelaFasesUi.icone_da_fase(3, true) == 3 and TelaFasesUi.icone_da_fase(3, false) == TelaFasesUi.ICONE_TRANCADA,
		"cada fase tem o seu icone de 9x9 na selecao (e o cadeado nas trancadas)")
	var lv: Array = Game.layout_menus.atual()
	var extra := 1 if OS.is_debug_build() else 0  # LABORATÓRIO
	verifica.check(lv.size() == Game.fases.lista.size() + 1 + extra and lv[0]["label"] == "TUTORIAL",
		"lista de fases (+ laboratorio em debug) + VOLTAR")
	var pontos := PontosMapa.pontos()
	verifica.check(pontos.size() == ListaFases.new().lista.size()
		and Rect2(lv[0]["x1"], lv[0]["y1"], lv[0]["x2"] - lv[0]["x1"], lv[0]["y2"] - lv[0]["y1"]).has_point(pontos[0]),
		"FASES no mapa da aventura: cada fase e um marco no mapa (%d pontos)" % pontos.size())
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "main", "ESC na selecao volta ao menu")


func _opcoes_e_controles() -> void:
	Game.acoes_menu.executar("OPÇÕES")
	verifica.check(Game.layout_menus.atual().map(func(r): return r["label"]) == ["TELA", "TAMANHO", "MÚSICA", "SONS",
		"CONTROLES", "CRÉDITOS", "VOLTAR"], "OPÇÕES: ajustes, CONTROLES, CRÉDITOS e VOLTAR")
	Game.acoes_menu.executar("CONTROLES")
	verifica.check(Game.estado.game_state == "controls", "CONTROLES abre pelas configuracoes")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "settings" and Game.estado.ui_selection == 4, "ESC em controles volta as configuracoes")
	var music_before := Game.config.music_volume
	Game.config.ajustar(2, -1)
	verifica.check(Game.config.music_volume == music_before - 1, "volume da musica ajustavel")
	verifica.check(Game.config.sfx_volume == 8, "volume dos efeitos separado")
	Game.acoes_menu.executar("CRÉDITOS")
	verifica.check(Game.estado.game_state == "credits", "CRÉDITOS abre pelas opcoes")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "settings" and Game.estado.ui_selection == 5, "ESC nos creditos volta as opcoes")
	Game.acoes_menu.voltar()
	verifica.check(Game.estado.game_state == "main", "ESC nas opcoes volta ao menu")


func _continuar_abre_a_cutscene() -> void:
	# a fase atual e a primeira (indice 0, a fazenda): CONTINUAR passa pela cutscene inicial
	Game.acoes_menu.executar("CONTINUAR")
	await mundo.wait_room("cutscene_inicial")
	verifica.check(Game.estado.game_state == "cutscene" and not Game.estado.in_level, "CONTINUAR na fase 1 abre a cutscene inicial")
	await comandos.frames(10)
	arvore.current_scene.relogio.t = 1.0  # (so avanca depois de 0,5 s de cutscene)
	await mundo.pular_cutscene()
	await mundo.wait_level()
	verifica.check(Game.estado.in_level and Game.estado.current_level_name == ArquivosTeste.FIXTURE, "CONTINUAR entra na fase depois da cutscene")
	Game.go_to_menu()
	await mundo.wait_room("menu")
