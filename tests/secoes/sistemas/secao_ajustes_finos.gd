class_name SecaoAjustesFinos
extends RefCounted
## Defeitos pequenos da inspecao de 2026-12-22: foco perdido no meio do fade, cortina trocada, a chave
## dourada do HUD, itens com o pato derrotado, caixa largada sem espaco, tabua fina, grade que ainda
## esta aberta, junco da ponta, OPCOES no celular e avisos de alvo que nao existe.

const AlvosAcionados := preload("res://scripts/nucleo/alvos_acionados.gd")
const PlataformaCai := preload("res://scripts/objetos/plataforma_cai.gd")
const Porta := preload("res://scripts/objetos/porta.gd")
const CHAO_LIVRE := Vector2(400, 400)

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
	await _foco_perdido_no_fade()
	await _foco_perdido_na_cutscene()
	await _cortina_trocada()
	_chave_dourada_da_tentativa()
	await _derrotado_nao_pega_item()
	await _caixa_sem_espaco()
	_tabua_fina()
	await _grade_ainda_aberta()
	_junco_na_ponta()
	_opcoes_no_celular()
	_alvo_ausente()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _foco_perdido_no_fade() -> void:
	print("-- foco: alt-tab com a tela escurecendo")
	Game.play_level(0)
	await comandos.frames(3)
	Game.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	verifica.check(Game.estado.transitioning and Game.estado.game_state == "playing", "durante a troca de cena nada pausa ainda")
	await mundo.wait_level()
	await comandos.frames(2)
	verifica.check(Game.estado.game_state == "pause", "sem o foco, a fase abre ja pausada (%s)" % Game.estado.game_state)
	Game.estado.game_state = "playing"
	await comandos.frames(3)
	verifica.check(Game.estado.game_state == "playing", "e CONTINUAR nao pausa de novo")
	Game.play_level(0)
	await comandos.frames(3)
	Game.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	Game.notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await mundo.wait_level()
	await comandos.frames(3)
	verifica.check(Game.estado.game_state == "playing", "se o foco voltou antes, a fase abre jogando")


## A cena anda pelo relogio e abre a fase sozinha, com o jogador fora.
func _foco_perdido_na_cutscene() -> void:
	Game.start_new_game()
	await mundo.wait_room("cutscene_inicial")
	await comandos.frames(20)
	Game.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	verifica.check(Game.estado.game_state == "cutscene", "sem o foco, a cutscene continua")
	arvore.current_scene.relogio.t = 37.5
	await mundo.wait_level()
	await comandos.frames(2)
	verifica.check(Game.estado.game_state == "pause", "e a fase depois dela abre pausada (%s)" % Game.estado.game_state)
	Game.estado.game_state = "playing"


func _cortina_trocada() -> void:
	print("-- cortina: um fade trocado por outro termina para quem esperava")
	var cortina := CortinaFade.new()
	arvore.root.add_child(cortina)
	var terminou: Array[String] = []
	var esperar := func(nome: String, fade: Callable) -> void:
		await fade.call(0.1)
		terminou.append(nome)
	esperar.call("clarear", cortina.clarear)
	await comandos.frames(2)
	esperar.call("escurecer", cortina.escurecer)
	verifica.check(terminou == ["clarear"], "quem esperava o fade trocado segue na hora (%s)" % [terminou])
	await comandos.frames(12)
	verifica.check(terminou == ["clarear", "escurecer"] and is_equal_approx(cortina.color.a, 1.0), "e o novo vai ate o fim (%s)" % [terminou])
	cortina.queue_free()


func _chave_dourada_da_tentativa() -> void:
	print("-- HUD: a chave dourada so depois de pega nesta tentativa")
	var chave_antes := Game.progresso.chave_rei
	Game.progresso.chave_rei = true
	Game.partida.zerar_fase()
	verifica.check(not Game.ui.hud.chaves.mostra_chave_do_rei(), "rejogando com a chave no save, o HUD comeca sem ela")
	Game.partida.chave_do_rei = true
	verifica.check(Game.ui.hud.chaves.mostra_chave_do_rei(), "pega, ela aparece")
	Game.partida.zerar_fase()
	verifica.check(not Game.partida.chave_do_rei and Game.progresso.chave_rei, "a fase nova limpa o HUD, nao o save")
	Game.progresso.chave_rei = chave_antes


func _derrotado_nao_pega_item() -> void:
	print("-- itens: o pato derrotado nao pega nada")
	var pato := mundo.player()
	var flor: Node2D = arvore.get_first_node_in_group("flor")
	mundo.reset_player(flor.global_position)
	pato.corpo.player_state = "dead"
	var flores := Game.partida.current_collectibles
	pato.toques.verificar()
	verifica.check(Game.partida.current_collectibles == flores and not flor.is_queued_for_deletion(), "caido em cima da flor, ela fica la")
	pato.corpo.player_state = "alive"
	pato.toques.verificar()
	verifica.check(Game.partida.current_collectibles == flores + 1, "de pe, ele a pega")


## Carregada com o alto tampado (teto baixo): fica do lado do pato, e nao la no comeco da fase.
func _caixa_sem_espaco() -> void:
	print("-- caixa: largada sem espaco em cima")
	await _abrir_fase("fase1")
	var pato := mundo.player()
	var caixa: Caixa = arvore.get_first_node_in_group("caixa")
	var pe := pato.position
	caixa.pick_up(pato)
	var teto := _solido_em(Rect2(pe.x - 8.0, pe.y - 34.0, 16.0, 16.0))
	caixa.drop()
	verifica.check(absf(absf(caixa.position.x - pe.x) - 16.0) < 0.5 and absf(caixa.position.y - pe.y) < 1.0,
		"ela pousa ao lado dele (%s, pato em %s)" % [caixa.position, pe])
	caixa.pick_up(pato)
	var paredes := [_solido_em(Rect2(pe.x - 26.0, pe.y - 34.0, 16.0, 34.0)), _solido_em(Rect2(pe.x + 10.0, pe.y - 34.0, 16.0, 34.0))]
	caixa.drop()
	verifica.check(caixa.position == caixa.corpo.inicio, "sem lado livre, volta para onde comecou")
	teto.free()
	for parede: Node in paredes:
		parede.free()


func _solido_em(r: Rect2) -> Node2D:
	var solido := SolidoDeTeste.new()
	solido.retangulo = r
	solido.add_to_group("solid")
	arvore.current_scene.add_child(solido)
	return solido


func _tabua_fina() -> void:
	print("-- plataforma que cai: a colisao tem a grossura do desenho")
	var peca := PlataformaCai.new()
	peca.position = CHAO_LIVRE
	verifica.check(_retangulo(peca, "pedra") == Rect2(400, 384, 32, 16), "pedra: o bloco inteiro")
	verifica.check(_retangulo(peca, "madeira") == Rect2(400, 384, 32, 8), "tabua: o mesmo topo, metade da altura")


func _retangulo(peca: Node2D, material_da_peca: String) -> Rect2:
	peca.set("material_da_peca", material_da_peca)
	arvore.root.add_child(peca)
	var r: Rect2 = peca.call("get_rect")
	arvore.root.remove_child(peca)
	return r


func _grade_ainda_aberta() -> void:
	print("-- grade levadica: enquanto da para passar, o desenho mostra o vao")
	var grade := Porta.new()
	grade.estilo_grade = true
	grade.fecha_depois = 60
	grade.position = CHAO_LIVRE + Vector2(0, -4000)
	arvore.current_scene.add_child(grade)
	grade.set_active(true)
	await comandos.frames(30)
	grade.set_active(false)
	var mais_baixo := 99.0
	while grade.is_open:
		mais_baixo = minf(mais_baixo, grade._cerca_q)
		await comandos.frames(1)
	verifica.check(mais_baixo >= Porta.QUASE_FECHADA and mais_baixo < 8.0, "aberta, ela desce ate o quadro %.1f, nao ate o chao" % mais_baixo)
	await comandos.frames(20)
	verifica.check(is_zero_approx(grade._cerca_q), "fechada de verdade, encosta no chao")
	grade.queue_free()


func _junco_na_ponta() -> void:
	print("-- moita de juncos: cobre a largura toda")
	var moita := MoitaJuncos.new()
	var certas := true
	for largura: int in [2, 3, 4, 5, 6]:
		moita.tiles_w = largura
		var xs := moita.lugares_dos_juncos()
		certas = certas and is_zero_approx(xs[0]) and is_equal_approx(xs[-1] + MoitaJuncos.BLOCO, MoitaJuncos.BLOCO * largura)
	verifica.check(certas, "o primeiro e o ultimo junco ficam nas duas bordas de onde o pato se esconde")
	moita.free()


func _opcoes_no_celular() -> void:
	print("-- OPCOES no celular")
	var nomes := func(aba: int, celular: bool) -> Array:
		return LayoutOpcoes.botoes(aba, celular).slice(4).map(func(b: Dictionary) -> String: return b["label"])
	verifica.check(nomes.call(LayoutOpcoes.ABA_TELA, true) == ["TREMOR", "VOLTAR"], "TELA: sem MODO nem TAMANHO de janela")
	verifica.check(nomes.call(LayoutOpcoes.ABA_JOGO, true) == ["CRÉDITOS", "APAGAR PROGRESSO", "VOLTAR"], "JOGO: o TREMOR nao se repete")
	verifica.check(nomes.call(LayoutOpcoes.ABA_TELA, false) == ["MODO", "TAMANHO", "VOLTAR"], "no computador continua igual")
	var antes := Game.toque.usando_toque
	Game.toque.usando_toque = true
	verifica.check(Game.ui.menus.opcoes.dica({"label": "VOLTAR"}).is_empty() and Game.ui.menus.controles.dica().is_empty(),
		"tocando na tela, nada manda apertar ENTER nem ESC")
	Game.toque.usando_toque = false
	verifica.check(Game.ui.menus.opcoes.dica({"label": "VOLTAR"}).contains("ESC"), "com teclado, a dica volta")
	Game.toque.usando_toque = antes


func _alvo_ausente() -> void:
	print("-- avisos: alvo que nao existe")
	var dono := Node2D.new()
	dono.name = "PlacaTorta"
	arvore.current_scene.add_child(dono)
	dono.owner = arvore.current_scene
	var campos := AlvosAcionados.campos_do_ausente(dono, ^"../Sumido", "uma porta")
	verifica.check(campos == {"fase": "fase1", "no": "PlacaTorta", "alvo": "../Sumido", "esperado": "uma porta"},
		"o aviso diz a fase, o no e o alvo (%s)" % campos)
	dono.free()


func _abrir_fase(id: String) -> void:
	Game.estado.game_state = "playing"
	Game.room_goto(id)
	await mundo.wait_level()
	mundo.parar_inimigos()
	await comandos.frames(60)
