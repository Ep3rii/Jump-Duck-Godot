class_name SecaoHud
extends RefCounted
## HUD (pedido 2026-12-21): contador de flores que some e pula, coracoes que tremem ao perder
## vida e a faixa da pena dourada com uma pena por fase. Os tempos rodam num relogio de teste.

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
	_coracoes_tremem()
	_faixa_da_pena()
	await _pena_na_fase()


func _passa(ms: int, quadro: Callable) -> void:
	var fim := _agora + ms
	while _agora < fim:
		_agora += QUADRO_MS
		quadro.call()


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


func _faixa_da_pena() -> void:
	print("-- HUD: faixa da pena dourada")
	var fases := ListaFases.new()
	var progresso := ProgressoSalvo.new(fases)
	progresso.penas = {"tutorial": true, "fase2": true}
	var faixa := FaixaPenaUi.new(null, null, progresso, fases)
	verifica.check(not faixa.na_tela(), "sem pena nova, nenhuma faixa")
	faixa.atualiza(_agora, true)
	faixa.mostrar("fase2")
	var entrando := faixa.deslocamento()
	verifica.check(faixa.penas_acesas().count(true) == 1 and entrando < -FaixaPenaUi.ALTURA, "a pena nova entra apagada, com a faixa fora da tela")
	_passa(1000, func() -> void: faixa.atualiza(_agora, true))
	var acesas := faixa.penas_acesas()
	verifica.check(acesas.size() == 10 and acesas.count(true) == 2 and acesas[0] and acesas[2] and faixa.deslocamento() == 0.0,
		"dez penas, na ordem das fases, as encontradas acesas (%s)" % [acesas])
	_passa(5000, func() -> void: faixa.atualiza(_agora, false))
	verifica.check(faixa.na_tela(), "a pausa segura a faixa")
	_passa(FaixaPenaUi.DURACAO_MS, func() -> void: faixa.atualiza(_agora, true))
	verifica.check(not faixa.na_tela(), "depois de 2,5 s ela vai embora")


func _pena_na_fase() -> void:
	print("-- HUD: pegar a pena na fase")
	Game.estado.game_state = "playing"
	Game.room_goto("fase1")
	await mundo.wait_level()
	var penas_antes := Game.progresso.penas.duplicate()
	var pena: Node = mundo.player().get_tree().get_first_node_in_group("pena_dourada")
	pena.collect(mundo.player())
	verifica.check(Game.ui.faixa_pena.na_tela() and Game.progresso.tem_pena("fase1"), "pegar a pena mostra a faixa")
	await comandos.frames(3)
	Game.progresso.penas = penas_antes
	Game.progresso.salvar()
	Game.go_to_menu()
	await mundo.wait_room("menu")
