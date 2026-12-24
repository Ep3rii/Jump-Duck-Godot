class_name SecaoHud
extends RefCounted
## HUD (pedido 2026-12-21): contador de flores que some e pula, coracoes que tremem ao perder
## vida e a faixa da pena dourada com as penas da fase. Os tempos rodam num relogio de teste.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADRO_MS := 16

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _agora := 0
var _parado := false


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_contador_de_flores()
	_chaves_pequenas()
	_coracoes_tremem()
	_coracao_inteiro()
	_faixa_da_pena()
	await _pena_na_fase()


func _passa(ms: int, quadro: Callable) -> void:
	var fim := _agora + ms
	while _agora < fim:
		_agora += QUADRO_MS
		quadro.call()


## Pedido 2026-12-22: as chaves do HUD menores que as da fase (16x16).
func _chaves_pequenas() -> void:
	print("-- HUD: chaves pequenas")
	var icones := Sprites.art(HudChavesUi.ARTE)
	verifica.check(icones != null and icones.get_size() == HudChavesUi.TAMANHO * Vector2(2, 1) and HudChavesUi.TAMANHO.y < 16.0,
		"a chave comum e a dourada tem icone proprio, menor que a chave da fase")


func _contador_de_flores() -> void:
	print("-- HUD: contador de flores discreto")
	var partida := Partida.new()
	var flores := HudFloresUi.new(null, null, partida, func() -> bool: return _parado)
	var quadro := func() -> void: flores.atualiza(_agora, false)
	quadro.call()
	verifica.check(flores.na_tela(), "no comeco da fase o contador aparece")
	partida.level_elapsed_seconds = 5.0
	_passa(HudFloresUi.FICA_MS - 200, quadro)
	var antes := flores.na_tela()
	_passa(600, quadro)
	verifica.check(antes and not flores.na_tela(), "some depois de 4 s andando")
	partida.current_collectibles = 1
	_passa(200, quadro)
	verifica.check(flores.na_tela() and flores.pulando(), "pegar uma flor traz o contador de volta, com um pulinho")
	_passa(PuloUi.DURACAO_MS, quadro)
	verifica.check(flores.na_tela() and not flores.pulando(), "o pulinho acaba e o contador fica")
	_passa(HudFloresUi.FICA_MS + 400, quadro)
	_parado = true
	_passa(HudFloresUi.PARADO_MS - 100, quadro)
	antes = flores.na_tela()
	_passa(300, quadro)
	verifica.check(not antes and flores.na_tela(), "volta com o pato parado por 1 s")
	_parado = false
	_passa(2000, quadro)
	antes = flores.na_tela()
	_agora += QUADRO_MS
	flores.atualiza(_agora, true)
	verifica.check(not antes and flores.na_tela(), "aparece na pausa")
	partida.current_collectibles = 0
	_passa(200, quadro)
	verifica.check(not flores.pulando(), "recomecar a fase nao faz o contador pular")
	verifica.check(PuloUi.ALTURAS.size() == 16 and PuloUi.altura(-1) == 0 and PuloUi.altura(PuloUi.DURACAO_MS) == 0,
		"o pulinho tem 16 quadros e volta ao lugar")


func _coracoes_tremem() -> void:
	print("-- HUD: tremor dos coracoes")
	var partida := Partida.new()
	var permitido := [true]
	var coracoes := HudCoracoesUi.new(null, partida, func() -> bool: return permitido[0])
	coracoes.atualiza(1000)
	verifica.check(coracoes.tremor(1000) == Vector2.ZERO, "sem perder vida, parados")
	partida.player_lives = 2
	coracoes.atualiza(1016)
	var maior := 0.0
	for ms in range(1016, 1016 + HudCoracoesUi.TREMOR_MS, QUADRO_MS):
		maior = maxf(maior, absf(coracoes.tremor(ms).x))
	verifica.check(maior == 1.0 and coracoes.tremor(1016 + HudCoracoesUi.TREMOR_MS) == Vector2.ZERO,
		"perdeu vida: tremem 1 px e param")
	partida.player_lives = 3
	coracoes.atualiza(3000)
	verifica.check(coracoes.tremor(3000) == Vector2.ZERO, "ganhar vida nao treme")
	permitido[0] = false
	partida.player_lives = 2
	coracoes.atualiza(4000)
	verifica.check(coracoes.tremor(4000) == Vector2.ZERO, "com o TREMOR desligado nas opcoes, nao tremem")


## A tira do coracao nunca sai cortada pela celula e a batida mantem o centro e a forma.
func _coracao_inteiro() -> void:
	print("-- HUD: coracao sem corte (ultima vida)")
	var tira: Image = load("res://assets/sprites/arte/coracao_hud.png").get_image()
	var celula := Vector2i(HudCoracoesUi.CELULA)
	var folga := Vector2i(HudCoracoesUi.FOLGA)
	verifica.check(tira.get_size() == Vector2i(celula.x * HudCoracoesUi.QUADROS, celula.y * 3), "tira em celulas de 20x24")
	var tortos := []
	for q in HudCoracoesUi.QUADROS:
		var quadro := tira.get_region(Rect2i(Vector2i(q, HudCoracoesUi.LINHA_PULSAR) * celula, celula))
		var r := quadro.get_used_rect()
		var centrado := r.position.x + r.end.x == celula.x
		if not centrado or r.position.y < 2 or r.end.y > 15 or r.position.x < folga.x:
			tortos.append([q, r])
	verifica.check(tortos.is_empty(), "a batida fica centrada e dentro do coracao parado (%s)" % [tortos])
	var cortados := []
	for q in HudCoracoesUi.QUADROS - 4:  # (os ultimos sao cacos soltos)
		var quadro := tira.get_region(Rect2i(Vector2i(q, HudCoracoesUi.LINHA_PERDER) * celula, celula))
		if quadro.get_used_rect().end.y >= celula.y + 1 or _toca_o_fundo(quadro):
			cortados.append(q)
	verifica.check(cortados.is_empty(), "as metades caem inteiras, sem corte embaixo (%s)" % [cortados])


## Miolo (e nao so contorno) na ultima linha = o desenho continuaria para fora da celula.
func _toca_o_fundo(quadro: Image) -> bool:
	for x in quadro.get_width():
		var cor := quadro.get_pixel(x, quadro.get_height() - 1)
		if cor.a > 0.0 and cor.r > 0.5:
			return true
	return false


func _faixa_da_pena() -> void:
	print("-- HUD: faixa da pena dourada")
	var faixa := FaixaPenaUi.new(null, null)
	verifica.check(not faixa.na_tela(), "sem pena nova, nenhuma faixa")
	faixa.atualiza(_agora, true)
	faixa.mostrar(2, 3)
	var entrando := faixa.deslocamento()
	verifica.check(faixa.penas_acesas().count(true) == 1 and entrando < -FaixaPenaUi.ALTURA, "a pena nova entra apagada, com a faixa fora da tela")
	_passa(1000, func() -> void: faixa.atualiza(_agora, true))
	var acesas := faixa.penas_acesas()
	verifica.check(acesas == ([true, true, false] as Array[bool]) and faixa.deslocamento() == 0.0,
		"so as penas da fase, as pegas acesas (%s)" % [acesas])
	_passa(5000, func() -> void: faixa.atualiza(_agora, false))
	verifica.check(faixa.na_tela(), "a pausa segura a faixa")
	_passa(FaixaPenaUi.DURACAO_MS, func() -> void: faixa.atualiza(_agora, true))
	verifica.check(not faixa.na_tela(), "depois de 2,5 s ela vai embora")
	faixa.mostrar(1, 1)
	_passa(1000, func() -> void: faixa.atualiza(_agora, true))
	verifica.check(faixa.titulo() == "PENAS DA FASE: 1 DE 1", "uma pena na fase: 1 de 1 (%s)" % faixa.titulo())
	for topo: float in [FaixaPenaUi.TOPO_Y, FaixaPenaUi.TOPO_Y_COM_TOQUE]:
		faixa.topo = topo
		verifica.check(LegendaUi.topo_da_caixa(faixa.base()) - 10.0 > topo + FaixaPenaUi.ALTURA, "a legenda (e a aba do nome) fica abaixo da faixa (y=%.0f)" % LegendaUi.topo_da_caixa(faixa.base()))
	verifica.check(FaixaPenaUi.TOPO_Y_COM_TOQUE > LayoutToque.PAUSA.end.y, "com toque, a faixa fica abaixo do botao de pausa")
	faixa.cancelar()
	verifica.check(LegendaUi.topo_da_caixa(faixa.base()) == LegendaUi.LEGENDA_Y, "sem a faixa, a legenda volta ao lugar dela")
	verifica.check(not faixa.na_tela(), "trocar de fase tira a faixa")


func _pena_na_fase() -> void:
	print("-- HUD: pegar a pena na fase")
	Game.estado.game_state = "playing"
	Game.room_goto("fase1")
	await mundo.wait_level()
	var penas_antes := Game.progresso.penas.duplicate()
	var chapeu_antes := Game.progresso.chapeu
	for fase: Dictionary in Game.fases.lista:
		Game.progresso.penas[fase["id"]] = true
	Game.progresso.penas.erase("fase1")
	mundo.player().arte.vestir_chapeu({})
	var pena: Node = mundo.player().get_tree().get_first_node_in_group("pena_dourada")
	pena.collect(mundo.player())
	verifica.check(Game.ui.faixa_pena.na_tela() and Game.progresso.tem_pena("fase1") and Game.partida.penas_pegas() == 1
		and Game.partida.total_penas == 1, "pegar a pena mostra a faixa: 1 de 1 na fase")
	verifica.check(Game.legendas.atual().get("nome", "?") == "", "o aviso do chapeu nao vira fala de personagem")
	verifica.check(mundo.player().arte.sprite.has_node("Chapeu"), "a ultima pena veste o chapeu na hora, sem esperar a proxima fase")
	verifica.check(not Game.progresso.registrar_pena("fase1") and Game.progresso.penas.size() == 10, "registrar a mesma pena de novo nao conta")
	Game.partida.player_lives = 1
	Game.restart_level()
	await mundo.wait_level()
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "RECOMEÇAR enche os coracoes")
	verifica.check(not Game.ui.faixa_pena.na_tela() and Game.progresso.tem_pena("fase1") and Game.partida.penas_pegas() == 0,
		"recomecar a fase tira a faixa, volta a conta da fase a 0 e guarda a pena no save")
	await comandos.frames(3)
	Game.progresso.penas = penas_antes
	Game.progresso.chapeu = chapeu_antes
	Game.progresso.salvar()
	Game.go_to_menu()
	await mundo.wait_room("menu")
