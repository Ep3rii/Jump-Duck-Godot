class_name SecaoFase3Derrota
extends RefCounted
## Fase 4 do jogo (id fase3), segunda parte: mordida presa no tronco, checkpoint que
## reinicia a luta, 5 pisoes, o jacare desmaiado como plataforma e a saida.

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _jacare: Node2D
var _arena: ArenaChefe
var _portao_entrada: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar(jacare: Node2D, arena: ArenaChefe, portao_entrada: PortaoArena) -> void:
	_jacare = jacare
	_arena = arena
	_portao_entrada = portao_entrada
	await _mordida_presa_no_tronco()
	await _crava_e_solta_o_tronco()
	await _checkpoint_reinicia()
	await _cinco_pisoes()
	await _desmaiado_mao_unica()
	await _saida()


func _mordida_presa_no_tronco() -> void:
	print("-- mordida presa no tronco")
	# esquiva certa: do tronco mordido para o vizinho (o corpo passa por baixo dele sem machucar)
	_jacare._hurt_until = -1
	_jacare.mordida.solta_tronco()  # (algum tronco ainda mordido pelo teste anterior volta a boiar)
	_jacare.corpo.state = "espera"
	mundo.reset_player(Vector2(SecaoFase3.X0 + 880.0, 298))  # parado no tronco 1
	await comandos.frames(30)
	_jacare.corpo.state = "mordida_aviso"
	_jacare.corpo.timer = 999
	_jacare.corpo.dir = 1
	_jacare.position = Vector2(SecaoFase3.X0 + 917.0, _jacare.corpo.surface())  # bote na ponta esquerda do tronco 2
	var esquiva_ok := true
	var visto := ""
	for i in 60:
		await comandos.frames(1)
		if _jacare.get_mask().intersects(mundo.player().get_mask()) and esquiva_ok:
			esquiva_ok = false
			visto = "%s %s x %s %s" % [_jacare.corpo.state, _jacare.get_mask(), mundo.player().get_mask(), mundo.player().position]
	verifica.check(esquiva_ok and Game.partida.player_lives == Game.partida.max_lives,
		"esquiva para o tronco vizinho: o bote na ponta do outro tronco nao machuca (%s)" % visto)
	# o bote acerta quem ficou no tronco
	_jacare.corpo.state = "espera"  # (parado enquanto o pato assenta no tronco)
	mundo.reset_player(Vector2(SecaoFase3.X0 + 960.0, 298))
	await comandos.frames(20)
	_jacare.ciclo.force_state("mordida_aviso", 1)
	var morde_preso := false
	for i in 40:
		await comandos.frames(1)
		morde_preso = morde_preso or _jacare.corpo.state == "preso"
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1 and not morde_preso,
		"o bote acerta o pato parado no tronco (e ele solta, sem ficar preso)")


func _crava_e_solta_o_tronco() -> void:
	await comandos.frames(90)
	# pulou fora: a boca crava na ponta do tronco
	mundo.reset_player(Vector2(SecaoFase3.X0 + 842.0, 330))
	mundo.player().corpo.swim = "dive"
	_jacare.ciclo.force_state("preso", 999)
	var ponta_ok: bool = _jacare.mordida.tronco != null and absf(_jacare.position.x - _jacare.mordida.bite_x) < 0.5 		and absf(_jacare.mordida.bite_x - ((_jacare.mordida.tronco.get_rect().position.x if _jacare.corpo.dir == 1 else _jacare.mordida.tronco.get_rect().end.x)
			- _jacare.mordida.PRESO_ALCANCE * _jacare.corpo.dir)) < 0.5
	verifica.check(ponta_ok and _jacare.mordida.tronco.esta_mordido(), "preso crava a boca na ponta do tronco (x=%.0f)" % _jacare.position.x)
	verifica.check(not _jacare.harmful() and _jacare.vida.pode_levar_golpe(), "preso (estrelinhas): nao machuca e pode ser pisado")
	mundo.reset_player(Vector2(_jacare.position.x - 20.0 * _jacare.corpo.dir, 310))
	await comandos.frames(20)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "encostar no jacare preso nao machuca")
	# soltou: quem esta parado na ponta do tronco mordido nao leva dano enquanto ele mergulha
	var t_mordido: TroncoBoiando = _jacare.mordida.tronco
	var ponta_x: float = t_mordido.get_rect().position.x + 6.0 if _jacare.corpo.dir == 1 else t_mordido.get_rect().end.x - 6.0
	_jacare.corpo.timer = 2
	await comandos.frames(1)
	mundo.reset_player(Vector2(ponta_x, 298))
	var soltou_seguro := true
	var nadou := false
	for i in 40:
		await comandos.frames(1)
		if _jacare.corpo.state != "nadando":
			continue
		nadou = true
		if _jacare.corpo.carencia > 0:
			soltou_seguro = soltou_seguro and not _jacare.harmful()
	verifica.check(nadou and soltou_seguro and Game.partida.player_lives == Game.partida.max_lives,
		"soltar o tronco nao machuca quem esta na ponta dele")
	_jacare.hp = 5  # (parado em cima da cabeca o pato pode ter pisado: volta inteiro)
	Game.partida.boss_hp = 5
	_jacare._hurt_until = -1


func _checkpoint_reinicia() -> void:
	# 1 pisao deixa marca; reaparecer no checkpoint reabre tudo e o chefe volta inteiro
	_jacare.ciclo.force_state("preso", 999)
	await comandos.frames(2)
	mundo.reset_player(Vector2(_jacare.position.x, 260))
	mundo.player().corpo.spdv = 3.0
	await comandos.frames(12)
	verifica.check(is_instance_valid(_jacare) and _jacare.hp == 4 and _jacare.corpo.dano() == 1,
		"golpe deixa marca de dano (estagio %d)" % (_jacare.corpo.dano() if is_instance_valid(_jacare) else -1))
	mundo.reset_player(mundo.node("Itens/Checkpoint1").position)
	await comandos.frames(3)
	verifica.check(_arena.ciclo.estado == "aberta" and _portao_entrada.aberto() and not Game.sala.camera_limit.has_area(),
		"pato no checkpoint: arena reabre e a camera solta")
	verifica.check(Game.audio.musica_atual == "brejo", "fora da arena volta a musica do brejo (%s)" % Game.audio.musica_atual)
	verifica.check(_jacare.corpo.state == "espera" and _jacare.hp == 5 and _jacare.corpo.dano() == 0, "chefe volta ao inicio, inteiro")
	mundo.reset_player(Vector2(SecaoFase3.X0 + 838.0, 304))
	await comandos.frames(50)
	verifica.check(_arena.ciclo.estado == "luta" and _jacare.corpo.state != "espera", "entrar de novo recomeca a luta")
	verifica.check(Game.audio.musica_atual == "chefe", "na luta toca a musica de chefe (%s)" % Game.audio.musica_atual)


func _cinco_pisoes() -> void:
	# 5 pisoes no jacare preso no tronco derrotam e abrem a saida
	for k in 5:
		if not is_instance_valid(_jacare) or _jacare.is_queued_for_deletion():
			break
		_jacare.ciclo.force_state("preso", 999)
		await comandos.frames(2)
		mundo.reset_player(Vector2(_jacare.position.x, 260))
		mundo.player().corpo.spdv = 3.0
		await comandos.frames(12)
		if k == 0:
			verifica.check(is_instance_valid(_jacare) and _jacare.hp == 4 and _jacare.corpo.state == "ferido" and Game.partida.boss_hp == 4,
				"pisao no jacare preso tira 1 de vida")
			verifica.check(Game.partida.player_lives == Game.partida.max_lives, "pisao certo nao machuca")
		if k > 0 and k < 4:
			var estagio: int = _jacare.corpo.dano() if is_instance_valid(_jacare) else -1
			verifica.check(estagio == k + 1, "as marcas de dano se somam (estagio %d)" % estagio)
		if k == 4:
			verifica.check(_arena.ciclo.estado == "vencida" and not _arena.portoes.saida[0].aberto() and Game.sala.camera_limit.has_area(),
				"logo depois da vitoria a camera ainda esta presa")
			break
		await comandos.frames(60)
	verifica.check(is_instance_valid(_jacare) and _jacare.derrotado and _jacare.corpo.state in ["desmaio", "desmaiado"]
		and not _jacare.is_in_group("enemy") and not _jacare.harmful(),
		"5 pisoes derrotam o jacare gigante: ele desmaia no lugar (nao some)")
	for i in 200:
		await comandos.frames(1)
		if _arena.ciclo.estado == "liberada":
			break
	verifica.check(_arena.ciclo.estado == "liberada" and _arena.portoes.saida[0].aberto() and not _arena.portoes.saida[0].is_in_group("solid")
		and not Game.sala.camera_limit.has_area() and not Game.partida.boss_visible,
		"saida abre e a camera solta para mostrar a continuacao")
	verifica.check(Game.audio.musica_atual == "brejo", "vencido o chefe volta a musica da fase (%s)" % Game.audio.musica_atual)
	verifica.check(is_instance_valid(_jacare) and _jacare.corpo.state == "desmaiado" and _jacare.position.y == _jacare.corpo.y_boia,
		"o jacare desmaiado continua boiando no lugar depois de a saida abrir")


func _desmaiado_mao_unica() -> void:
	print("-- jacare desmaiado: plataforma de mao unica")
	mundo.reset_player(Vector2(_jacare.position.x, 250))
	for i in 60:
		await comandos.frames(1)
		if mundo.player().position.y == _jacare.get_rect().position.y:
			break
	await comandos.frames(5)
	verifica.check(mundo.player().position.y == _jacare.get_rect().position.y and Game.partida.player_lives == Game.partida.max_lives,
		"o pato solto em cima pousa no dorso do jacare desmaiado sem se machucar (y=%.0f)" % mundo.player().position.y)
	mundo.reset_player(Vector2(_jacare.position.x - 30.0, 330))
	mundo.player().corpo.swim = "dive"
	await comandos.frames(3)
	verifica.check(not _jacare.is_in_group("solid"), "nadando por baixo o dorso nao e solido")
	await comandos.play(40, [KEY_DOWN, KEY_RIGHT])
	verifica.check(mundo.player().position.x > _jacare.position.x + 10.0 and Game.partida.player_lives == Game.partida.max_lives,
		"o pato nada por baixo do jacare desmaiado (x=%.0f)" % mundo.player().position.x)


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase3"), "saida conclui a fase 3 e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 3 leva a fase 4")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
