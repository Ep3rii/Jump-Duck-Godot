class_name SecaoFaseFinal
extends RefCounted
## Fase 10 do jogo (id fase_final): casinha da escada, corredor e porta grande ate a arena.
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
	await _comeca_na_casinha_da_escada()
	await _nao_volta_para_a_casinha()
	await _abre_a_porta_grande()
	await _arena_isolada()
	await _luta.rodar(_rei, _arena, _entrada, _saida)
	await _golpes.rodar(_rei)
	await _derrota.rodar(_rei, _arena, _saida)


func _comeca_na_casinha_da_escada() -> void:
	print("-- fase final (chefe gaviao)")
	verifica.check(Game.estado.current_level_name == "fase_final" and Game.partida.total_collectibles == 3, "fase final carregada com 3 flores")
	print("-- fase 10: o terraco, o corredor e a porta grande")
	_porta_grande = mundo.node("Mecanicas/PortaGrande")
	_arena_corredor = mundo.node("Mecanicas/ArenaChefe")
	Game.progresso.chave_rei = false
	var parallax: Node2D = mundo.node("Parallax")
	# pedido 2026-12-13: terraco a ceu aberto numa tarde sombria
	verifica.check(parallax.cenario == 0 and parallax.hora == 6, "fase 10: ceu aberto, tarde sombria")
	var porta_casinha: Node2D = mundo.node("Mecanicas/PortaCasinha")
	verifica.check(porta_casinha.is_open and mundo.player().get_tree().current_scene.get_node_or_null("Mecanicas/PortaoTopo") == null,
		"a fase 10 comeca na porta aberta da casinha da escada (sem o portao antigo)")
	# arena aberta (barreira invisivel) e maior que a do jacare (512 px)
	verifica.check(_arena_corredor.portoes_invisiveis and _arena_corredor.retangulo.size.x > 512.0
		and _arena_corredor.retangulo.position.x == 1520.0 and mundo.node("Entidades/Gaviao").limite_esq == 1536.0,
		"arena do Rei aberta e mais larga que a do jacare (%s)" % [_arena_corredor.retangulo])
	await torre.confere_chegada(Vector2(104, 192))
	mundo.park_birds()


func _nao_volta_para_a_casinha() -> void:
	print("-- fase 10: a casinha fica para tras")
	await comandos.hold(KEY_LEFT, 60)
	verifica.check(mundo.player().position.x >= 72.0 and mundo.player().corpo.player_state == "alive",
		"a parede da casinha segura o pato (x=%.0f)" % mundo.player().position.x)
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
	# arena isolada (arena_chefe.gd): barreira invisivel na entrada e na saida
	_arena = mundo.node("Mecanicas/ArenaChefe")
	_entrada = _arena.portoes.entrada[0]
	_saida = _arena.portoes.saida[0]
	await comandos.frames(5)
	verifica.check(_rei.corpo.state == "espera" and _arena.ciclo.estado == "aberta" and _entrada.aberto() and _saida.aberto()
		and _arena.tipo_portao == "torre", "gaviao espera; arena aberta (barreira invisivel)")
	verifica.check(_rei.get_mask().size == Vector2(36, 22) and _rei.sombra_largura() >= 38.0,
		"gaviao chefe grande e gordo (quadro 48, corpo 36x22)")
