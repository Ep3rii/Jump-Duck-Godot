class_name SecaoFaseFinal
extends RefCounted
## Fase 10 do jogo (id fase_final): portao do topo, corredor e porta grande ate a arena.
## A luta fica em SecaoFaseFinalLuta, SecaoFaseFinalGolpes e SecaoFaseFinalDerrota.

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste
var _luta: SecaoFaseFinalLuta
var _golpes: SecaoFaseFinalGolpes
var _derrota: SecaoFaseFinalDerrota
var _porta_grande: Node2D
var _arena_corredor: ArenaChefe
var _portao_topo: PortaoTopo
var _rei: Node2D
var _arena: ArenaChefe
var _entrada: PortaoArena
var _saida: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	torre = contexto.torre
	_luta = SecaoFaseFinalLuta.new(contexto)
	_golpes = SecaoFaseFinalGolpes.new(contexto)
	_derrota = SecaoFaseFinalDerrota.new(contexto)


func rodar() -> void:
	await _comeca_no_portao_do_topo()
	await _portao_fecha_atras()
	await _abre_a_porta_grande()
	await _arena_isolada()
	await _luta.rodar(_rei, _arena, _entrada, _saida)
	await _golpes.rodar(_rei)
	await _derrota.rodar(_rei, _arena, _saida)


func _comeca_no_portao_do_topo() -> void:
	print("-- fase final (chefe gaviao)")
	verifica.check(Game.estado.current_level_name == "fase_final" and Game.partida.total_collectibles == 3, "fase final carregada com 3 flores")
	print("-- fase 10: o corredor e a porta grande")
	_porta_grande = mundo.node("Mecanicas/PortaGrande")
	_arena_corredor = mundo.node("Mecanicas/ArenaChefe")
	Game.progresso.chave_rei = false
	_portao_topo = mundo.node("Mecanicas/PortaoTopo")
	verifica.check(_portao_topo.modo == 1 and _portao_topo.folhas.estado == "aberto", "a fase 10 comeca no portao do topo, aberto")
	verifica.check(_portao_topo.lado_frente() == -1 and is_equal_approx(_portao_topo.frente.muro_largura(), 16.0)
		and _portao_topo.get_node("Frente").z_index == -490,
		"fase 10: a frente do portao e o lado da borda esquerda, de onde o pato sai")
	verifica.check(_arena_corredor.retangulo.position.x == 1472.0 + 48.0 and mundo.node("Entidades/Gaviao").limite_esq == 1488.0 + 48.0,
		"a arena final fica 3 blocos mais para a direita")
	await torre.confere_chegada(Vector2(104, 192))
	mundo.park_birds()


func _portao_fecha_atras() -> void:
	print("-- fase 10: o portao fecha atras do pato (e nunca prende)")
	for i in 30:
		if _portao_topo.folhas.estado == "fechando":
			break
		await comandos.frames(1)
	verifica.check(_portao_topo.folhas.estado == "fechando", "chegou: o portao comeca a fechar atras dele (%s)" % _portao_topo.folhas.estado)
	await comandos.hold(KEY_LEFT, 30)
	verifica.check(_portao_topo.folhas.estado in ["abrindo", "aberto"] and not _portao_topo.get_rect().intersects(mundo.player().get_mask()),
		"voltando para as folhas o portao abre de novo (%s)" % _portao_topo.folhas.estado)
	await comandos.hold(KEY_LEFT, 40)
	verifica.check(mundo.player().position.x >= 24.0 and mundo.player().corpo.player_state == "alive",
		"a trava do lado de fora nao deixa o pato sair da sala (x=%.0f)" % mundo.player().position.x)
	var r0 := await percurso.andar_ate(KEY_RIGHT, func(): return mundo.player().position.x > 96.0, 120)
	for i in 200:
		if _portao_topo.folhas.estado == "fechado":
			break
		await comandos.frames(1)
	verifica.check(_portao_topo.folhas.estado == "fechado" and _portao_topo.folhas.quadro() == 8 and not _portao_topo.get_rect().intersects(mundo.player().get_mask()),
		"longe das folhas ele fecha de vez, com o pato do lado de dentro (%s)" % _portao_topo.folhas.estado)
	verifica.check(not _porta_grande.aberta() and Game.sala.camera_limit.has_area() and Game.sala.camera_limit.end.x <= _porta_grande.position.x + 12.5,
		"porta grande fechada: a camera nao mostra o outro lado")


func _abre_a_porta_grande() -> void:
	mundo.reset_player(_porta_grande.position + Vector2(-40, 0))
	Input.action_press("right")
	await comandos.frames(30)
	Input.action_release("right")
	verifica.check(not _porta_grande.aberta() and mundo.player().position.x < _porta_grande.position.x - 12.0
		and Game.legendas.atual().get("texto", "").contains("TRANCADA"), "sem a chave dourada a porta nao abre (e avisa)")
	Game.legendas.pular_todas()
	Game.progresso.chave_rei = true
	mundo.reset_player(_porta_grande.position + Vector2(-40, 0))
	Input.action_press("right")
	await comandos.frames(20)
	Input.action_release("right")
	verifica.check(_porta_grande.estado == "abrindo" and mundo.player().corpo.player_state == "auto", "com a chave: a fechadura gira e a porta abre")
	for i in 400:
		if _arena_corredor.ciclo.estado != "aberta":
			break
		await comandos.frames(1)
	verifica.check(_porta_grande.aberta() and _arena_corredor.ciclo.estado != "aberta" and mundo.player().position.x > _porta_grande.position.x + 48.0,
		"o pato entra sozinho e a arena do Rei fecha")
	var boss0: Node2D = mundo.node("Entidades/Gaviao")
	for i in 150:
		if boss0.corpo.state == "fala":
			break
		await comandos.frames(1)
	verifica.check(boss0.corpo.state == "fala" and Game.legendas.atual().get("texto", "").begins_with("REI GAVIÃO"),
		"fala curta do Rei antes da luta final")
	Game.legendas.pular_todas()


func _arena_isolada() -> void:
	Game.legendas.falas_automaticas = true  # (daqui em diante as falas do Rei passam sozinhas)
	mundo.reset_player(ArenaFinalTeste.ponto(32, 160))  # volta para o corredor: a arena reabre e tudo recomeca
	await comandos.frames(3)
	_rei = mundo.node("Entidades/Gaviao")
	# arena isolada (arena_chefe.gd): grade da torre na entrada e na saida, no lugar das portas
	_arena = mundo.node("Mecanicas/ArenaChefe")
	_entrada = _arena.portoes.entrada[0]
	_saida = _arena.portoes.saida[0]
	await comandos.frames(5)
	verifica.check(_rei.corpo.state == "espera" and _arena.ciclo.estado == "aberta" and _entrada.aberto() and _saida.aberto()
		and _arena.tipo_portao == "torre", "gaviao espera; arena aberta com a grade da torre")
	verifica.check(_rei.get_mask().size == Vector2(36, 22) and _rei.sombra_largura() >= 38.0,
		"gaviao chefe grande e gordo (quadro 48, corpo 36x22)")
