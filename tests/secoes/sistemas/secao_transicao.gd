class_name SecaoTransicao
extends RefCounted
## Troca de cena centralizada (Game.transicao): aperto duplo, titulo, limpeza e cena que nao existe;
## e a contagem de flores e penas (uma vez por item, uma pena por fase na aventura inteira).

const SAVE_DE_TESTE := "user://teste_penas.cfg"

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
	await _pedido_duplo_e_titulo()
	await _nada_sobra_da_sala_anterior()
	await _cena_que_nao_existe()
	_cada_item_conta_uma_vez()
	await _contador_de_penas()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _pedido_duplo_e_titulo() -> void:
	print("-- transicao: um pedido por vez")
	Game.go_to_menu()
	await mundo.wait_room("menu")
	var etapas: Array[int] = []
	Game.transicao.trocando.connect(func(_s: String) -> void: etapas.append(Game.transicao.etapa), CONNECT_ONE_SHOT)
	Game.play_level(1)
	await comandos.frames(3)
	Game.partida.total_score = 77
	Game.go_to_menu()  # aperto duplo: recusado sem mexer em nada
	Game.play_level(2)
	verifica.check(Game.transicao.etapa == TransicaoSalas.Etapa.ESCURECENDO and Game.estado.game_state == "playing"
		and Game.partida.total_score == 77, "aperto durante a troca nao muda menu, musica nem partida")
	Game.partida.total_score = 0
	var titulo := ""
	for i in 120:
		await comandos.frames(1)
		if titulo.is_empty():
			titulo = Game._fade.titulo_na_tela()
		if not Game.estado.transitioning:
			break
	verifica.check(titulo == "2. O CAMINHO" and Game._fade.titulo_na_tela().is_empty(), "a tela preta diz qual fase vem (%s)" % titulo)
	verifica.check(Game.sala.room == "fase1" and etapas == [TransicaoSalas.Etapa.TROCANDO], "abre a fase do primeiro pedido, uma vez so")
	await comandos.frames(30)
	verifica.check(Game.transicao.etapa == TransicaoSalas.Etapa.PARADA and is_zero_approx(Game._fade.color.a), "a tela clareia e a maquina para")


func _nada_sobra_da_sala_anterior() -> void:
	print("-- transicao: nada da fase anterior continua")
	Game.legendas.legendar(["FALA QUE FICOU"], 30.0, false)
	Game.sala.camera_limit = Rect2(0, 0, 384, 216)
	Game.partida.keys = 3
	Game.partida.collect_flower()
	mundo.player().corpo.carrying = null
	Game.go_to_next_level()
	await mundo.wait_level()
	verifica.check(Game.legendas.atual().is_empty() and Game.sala.camera_limit == Rect2()
		and not Game.ui.faixa_pena.na_tela(), "falas, camera presa e faixa da pena nao passam de fase")
	verifica.check(Game.partida.keys == 0 and Game.partida.current_collectibles == 0 and Game.partida.coletas.quantas("pena") == 0,
		"chaves, flores e coletas da tentativa comecam do zero")


func _cena_que_nao_existe() -> void:
	print("-- transicao: cena que nao abre")
	var sala := Game.sala.room
	var abriu: bool = await Game.transicao.ir_para("sala_que_nao_existe")
	await comandos.frames(2)
	verifica.check(not abriu and Game.sala.room == sala and Game.estado.in_level and not Game.estado.transitioning and not arvore.paused,
		"volta para a sala aberta, sem tela preta nem jogo pausado")


func _cada_item_conta_uma_vez() -> void:
	print("-- coletas: cada item conta uma vez")
	var coletas := ColetasFase.new()
	var item := Node.new()
	var primeira := coletas.registrar(item, "flor")
	var segunda := coletas.registrar(item, "flor")
	verifica.check(primeira and not segunda and coletas.quantas("flor") == 1, "o segundo aviso do mesmo item e recusado")
	coletas.zerar()
	verifica.check(coletas.quantas("flor") == 0 and coletas.registrar(item, "flor"), "fase nova: conta de novo")
	item.free()


## Jogo novo comeca em 0; cada fase soma no maximo 1; pegar de novo nao soma e a faixa diz isso.
func _contador_de_penas() -> void:
	print("-- penas: 0 no jogo novo, uma por fase")
	var fases := ListaFases.new()
	var progresso := ProgressoSalvo.new(fases)
	progresso.save_path = SAVE_DE_TESTE
	var faixa := FaixaPenaUi.new(null, null, progresso, fases)
	verifica.check(progresso.penas.is_empty(), "jogo novo: 0 penas")
	var titulos: Array[String] = []
	for id: String in ["tutorial", "fase1", "fase2", "fase2"]:
		var nova := progresso.registrar_pena(id)
		faixa.mostrar(id, nova)
		faixa.atualiza(0, true)
		for ms in range(0, 700, 40):
			faixa.atualiza(ms, true)
		titulos.append(faixa.titulo())
	verifica.check(titulos == ["PENA DOURADA: 1 DE 10", "PENA DOURADA: 2 DE 10", "PENA DOURADA: 3 DE 10", "PENA JÁ ENCONTRADA"],
		"a faixa conta 1, 2, 3 e avisa a repetida (%s)" % [titulos])
	progresso.apagar()
	var relido := ProgressoSalvo.new(fases)
	relido.save_path = SAVE_DE_TESTE
	relido.carregar()
	verifica.check(relido.penas.is_empty(), "APAGAR PROGRESSO volta a 0, tambem no arquivo")
	ArquivosTeste.apagar(SAVE_DE_TESTE)
	var avisos: Array = []
	var ouvinte := func(fase: String, nova: bool) -> void: avisos.append([fase, nova])
	Game.partida.pena_encontrada.connect(ouvinte)
	var pena: Node = arvore.get_first_node_in_group("pena_dourada")
	var penas_antes := Game.progresso.penas.duplicate()
	Game.progresso.penas.erase(Game.estado.current_level_name)
	pena.collect(mundo.player())
	pena.collect(mundo.player())
	Game.partida.pena_encontrada.disconnect(ouvinte)
	verifica.check(avisos == [[Game.estado.current_level_name, true]], "duas chamadas na mesma pena: um evento so (%s)" % [avisos])
	Game.progresso.penas = penas_antes
	Game.progresso.salvar()
	await comandos.frames(2)
