class_name SecaoPlataformaSuave
extends RefCounted
## Plataformas suaves (pedido do dono de 2026-12-24): a colisao segue em pixel inteiro, e o desenho da peca
## e de quem esta em cima mostra a fracao; a peca acelera na saida e freia na chegada.

const FASE_DO_ELEVADOR := 3
const FASE_DOS_LUSTRES := 4
const FASE_DAS_RODAS := 6
const FASE_DO_VENTO := 7
const FASE_DO_POCO := 8
## Maior mudanca do passo desenhado entre dois quadros (px do mundo).
const TRANCO_MAX := 0.15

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
	_marcha()
	await _abrir(FASE_DO_ELEVADOR)
	await _elevador_com_pato_e_caixa()
	await _desligada_no_meio()
	await _bando_leva_o_pato()
	await _tronco_afunda()
	await _abrir(FASE_DAS_RODAS)
	await _roda_do_relogio()
	await _pecas_das_outras_fases()
	Game.partida.debug_invincible = false
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _abrir(fase: int) -> void:
	Game.play_level(fase)
	await mundo.wait_level()
	mundo.parar_inimigos()
	Game.partida.debug_invincible = true


func _marcha() -> void:
	print("-- plataforma suave: acelera, freia e para na ponta")
	var marcha := MarchaSuave.new(10, 0.0, 48.0)
	var onde := 0.0
	var tranco := 0.0
	var antes := 0.0
	var quadros := 0
	while onde != 48.0 and quadros < 200:
		var novo := marcha.passo(onde, 48.0, 0.75)
		tranco = maxf(tranco, absf((novo - onde) - antes))
		antes = novo - onde
		onde = novo
		quadros += 1
	verifica.check(onde == 48.0 and marcha.parada() and tranco <= 0.16, "chega exato, sem tranco (%d quadros, %.3f px)" % [quadros, tranco])
	verifica.check(quadros < 48.0 / 0.75 + 14, "e quase no mesmo tempo de antes (%d quadros)" % quadros)
	var dentro := true
	for i in 400:  # muda de ideia a toda hora, tambem colado na ponta
		onde = marcha.passo(onde, 48.0 if i % 37 < 20 else 0.0, 0.75)
		dentro = dentro and onde >= 0.0 and onde <= 48.0
	verifica.check(dentro, "e nunca passa das pontas, nem mudando de ideia no caminho")


func _elevador_com_pato_e_caixa() -> void:
	print("-- plataforma suave: elevador com o pato e uma caixa")
	var elevador := mundo.node("Mecanicas/Elevador") as Node2D
	await _esperar_ponta(elevador, 0.0)
	var caixa := arvore.get_first_node_in_group("caixa") as Caixa
	caixa.position = elevador.position + Vector2(38, -16)
	mundo.reset_player(elevador.position + Vector2(12, -16))
	while elevador._wait > 0:
		await comandos.frames(1)
	await comandos.frames(40)  # ja na velocidade cheia
	var inteiro := true
	var juntos := true
	var desigual := 0.0
	var antes := _desenhado(elevador).y
	for i in 60:
		await comandos.frames(1)
		var agora := _desenhado(elevador).y
		desigual = maxf(desigual, absf((antes - agora) - elevador.velocidade))
		antes = agora
		inteiro = inteiro and elevador.position.y == roundf(elevador.position.y) and mundo.player().position.y == elevador.position.y - 16.0
		juntos = juntos and mundo.player().desvio_do_desenho() == elevador.desvio_do_desenho() \
			and mundo.player().arte.sprite.position == elevador.desvio_do_desenho() \
			and caixa.desvio_do_desenho() == elevador.desvio_do_desenho()
	verifica.check(desigual < 0.01, "sobe em passos iguais na tela (diferenca %.3f px)" % desigual)
	verifica.check(inteiro, "e a colisao continua em pixel inteiro, com o pato no topo")
	verifica.check(juntos, "o pato e a caixa sao desenhados com a mesma fracao")
	await comandos.press_key(KEY_X)
	if mundo.player().corpo.carrying == null:
		caixa.pick_up(mundo.player())
	var no_colo := true
	var viu_fracao := false
	for i in 6:  # a fracao aparece quadro sim, quadro nao
		await comandos.frames(1)
		no_colo = no_colo and caixa.corpo.state == "carried" and caixa.desvio_do_desenho() == elevador.desvio_do_desenho()
		viu_fracao = viu_fracao or caixa.desvio_do_desenho() != Vector2.ZERO
	verifica.check(no_colo and viu_fracao, "a caixa no colo tambem")
	caixa.drop()
	comandos.key_event(KEY_SPACE, true)
	await comandos.frames(6)
	verifica.check(mundo.player().desvio_do_desenho() == Vector2.ZERO and mundo.player().arte.sprite.position == Vector2.ZERO,
		"pulou: o pato volta a ser desenhado no lugar dele")
	comandos.key_event(KEY_SPACE, false)


func _desligada_no_meio() -> void:
	print("-- plataforma suave: desligada no meio do caminho")
	var pedra := mundo.node("Mecanicas/PedraMovel2") as Node2D
	await _esperar_ponta(pedra, 0.0)
	while pedra._wait > 0:
		await comandos.frames(1)
	await comandos.frames(80)
	pedra.set_active(false)
	var t_ao_desligar: float = pedra._t
	await comandos.frames(60)
	var t_parada: float = pedra._t
	await comandos.frames(20)
	verifica.check(t_parada > t_ao_desligar and pedra._t == t_parada, "freia e para (t %.3f -> %.3f)" % [t_ao_desligar, t_parada])
	pedra.set_active(true)
	await comandos.frames(30)
	verifica.check(pedra._t > t_parada, "religada, segue para o mesmo lado")


func _bando_leva_o_pato() -> void:
	print("-- plataforma suave: bando de aves")
	var bando := Bando.new()
	bando.rota = Vector2(120, -40)
	bando.position = (arvore.get_nodes_in_group("checkpoint")[0] as Node2D).position + Vector2(0, -90)
	arvore.current_scene.add_child(bando)
	bando.set_active(true)
	await comandos.frames(3)
	mundo.reset_player(bando.position)
	await _anda_liso(bando, 80, "o bando leva o pato sem saltos")
	bando.queue_free()
	await comandos.frames(1)


func _tronco_afunda() -> void:
	print("-- plataforma suave: tronco boiando")
	var tronco := mundo.node("Mecanicas/Travessia1a") as TroncoBoiando
	mundo.reset_player(tronco.get_rect().get_center() * Vector2(1, 0) + Vector2(0, tronco.get_rect().position.y))
	await _anda_liso(tronco, 40, "afunda sem saltos com o pato em cima", 1.0)
	verifica.check(tronco.afundado_px == tronco.afunda_px and tronco.desvio_do_desenho() == Vector2.ZERO, "e o desenho termina onde a colisao esta")


func _pecas_das_outras_fases() -> void:
	await _abrir(FASE_DOS_LUSTRES)
	print("-- plataforma suave: lustre")
	var lustre := arvore.current_scene.find_children("*", "Lustre", true, false)[0] as Lustre
	await _anda_liso(lustre, lustre.periodo, "o lustre balanca sem saltos")
	await _abrir(FASE_DO_VENTO)
	print("-- plataforma suave: cesto do vento")
	var cesto := arvore.current_scene.find_children("*", "CestoVento", true, false).filter(
		func(c: CestoVento) -> bool: return c.velocidade < 1.0)[0] as CestoVento
	await _anda_liso(cesto, 400, "o cesto lento acelera, anda e freia sem saltos")
	await _abrir(FASE_DO_POCO)
	print("-- plataforma suave: baldes e roda d'agua")
	var baldes := arvore.current_scene.find_children("*", "BaldesBica", true, false)[0] as BaldesBica
	await _anda_liso(baldes.prato(1), 400, "os baldes sobem e descem sem saltos")
	var roda := arvore.current_scene.find_children("*", "RodaDagua", true, false)[0] as RodaDagua
	roda.set_active(true)
	await _anda_liso(roda.estrado(0), 80, "a roda d'agua embala sem saltos")


## Durante 'quadros' quadros a peca se move, e o passo desenhado nunca muda mais que TRANCO_MAX de um quadro
## para o outro (a colisao em pixel inteiro muda de 0 para 1).
func _anda_liso(peca: Node2D, quadros: int, mensagem: String, andar_ao_menos := 10.0) -> void:
	var tranco := 0.0
	var andou := 0.0
	var antes := _desenhado(peca)
	var passo_antes := Vector2.ZERO
	for i in quadros:
		await comandos.frames(1)
		var passo := _desenhado(peca) - antes
		antes += passo
		andou += passo.length()
		if i > 0:
			tranco = maxf(tranco, passo.distance_to(passo_antes))
		passo_antes = passo
	verifica.check(tranco <= TRANCO_MAX and andou >= andar_ao_menos, "%s (andou %.0f px, tranco %.3f)" % [mensagem, andou, tranco])


func _roda_do_relogio() -> void:
	print("-- plataforma suave: roda do relogio")
	var roda := arvore.current_scene.find_children("*", "RodaRelogio", true, false)[0] as RodaRelogio
	var estrado := roda.estrado(0)
	var passo_certo := TAU * roda.raio / roda.periodo
	var desigual := 0.0
	var antes := _desenhado(estrado)
	for i in roda.periodo:
		await comandos.frames(1)
		var agora := _desenhado(estrado)
		desigual = maxf(desigual, absf(agora.distance_to(antes) - passo_certo))
		antes = agora
	verifica.check(desigual < 0.01, "o estrado gira em passos iguais (diferenca %.3f px)" % desigual)


func _desenhado(peca: Node2D) -> Vector2:
	return peca.get_rect().position + peca.desvio_do_desenho()


func _esperar_ponta(plataforma: Node2D, ponta: float) -> void:
	for i in 1200:
		if plataforma._t == ponta and plataforma._wait > 5:
			return
		await comandos.frames(1)
	verifica.check(false, "%s nao chegou na ponta %.0f (t=%.2f)" % [plataforma.name, ponta, plataforma._t])
