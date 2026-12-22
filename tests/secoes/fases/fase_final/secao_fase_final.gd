class_name SecaoFaseFinal
extends RefCounted
## Fase 10 do jogo (id fase_final), refeita em 2026-12-22: a carga e a arena aberta. Os mecanismos do caminho
## ficam em SecaoFaseFinalCaminho.
## A luta fica em SecaoFaseFinalLuta, SecaoFaseFinalGolpes e SecaoFaseFinalDerrota.

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste
var _caminho: SecaoFaseFinalCaminho
var _luta: SecaoFaseFinalLuta
var _golpes: SecaoFaseFinalGolpes
var _derrota: SecaoFaseFinalDerrota
var _arena_corredor: ArenaChefe
var _rei: Node2D
var _arena: ArenaChefe
var _entrada: PortaoArena
var _saida: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	torre = contexto.torre
	_caminho = SecaoFaseFinalCaminho.new(contexto)
	_luta = SecaoFaseFinalLuta.new(contexto)
	_golpes = SecaoFaseFinalGolpes.new(contexto)
	_derrota = SecaoFaseFinalDerrota.new(contexto)


func rodar() -> void:
	await _comeca_na_casinha_da_escada()
	await _nao_volta_para_o_poco()
	await _caminho.rodar()
	await _entra_na_arena()
	await _arena_isolada()
	await _luta.rodar(_rei, _arena, _entrada, _saida)
	await _golpes.rodar(_rei)
	await _derrota.rodar(_rei, _arena, _saida)


func _comeca_na_casinha_da_escada() -> void:
	print("-- fase final (chefe gaviao)")
	verifica.check(Game.estado.current_level_name == "fase_final" and Game.partida.total_collectibles == 9, "fase final carregada com 9 flores")
	print("-- fase 10: o terraco, por onde ela comeca")
	_arena_corredor = mundo.node("Mecanicas/ArenaChefe")
	var fundo: FundoFase = mundo.node("Fundo")
	# pedido 2026-12-13: terraco a ceu aberto numa tarde sombria
	verifica.check(fundo.tema == TemasFundo.Tema.TOPO and not fundo.por_dentro(), "fase 10: ceu aberto, tarde sombria")
	verifica.check(not fundo.has_node("Celeiro"), "nada de celeiro da fazenda no alto da torre")
	var porta_casinha: Node2D = mundo.node("Mecanicas/PortaCasinha")
	verifica.check(porta_casinha.is_open and mundo.player().get_tree().current_scene.get_node_or_null("Mecanicas/PortaoTopo") == null,
		"a fase 10 comeca na porta aberta da casinha da escada (sem o portao antigo)")
	# pedido 2026-12-13: sem a porta grande (a chave dourada abre o fim da fase 9)
	verifica.check(arvore.get_nodes_in_group("porta_trono").is_empty(), "sem porta grande antes da arena")
	verifica.check(mundo.player().position.x < porta_casinha.position.x and mundo.player().position.y == 416.0,
		"o pato entra pelo tapete da casinha, como saiu da fase 9 (%s)" % mundo.player().position)
	verifica.check(arvore.get_nodes_in_group("ave").size() == 9 and arvore.get_nodes_in_group("aguia").is_empty(),
		"6 gavioezinhos e 3 corvos, sem aguia (%d aves)" % arvore.get_nodes_in_group("ave").size())
	# arena aberta (barreira invisivel) e maior que a do jacare (512 px)
	verifica.check(_arena_corredor.portoes_invisiveis and _arena_corredor.retangulo.size.x > 512.0
		and _arena_corredor.retangulo.position.x == 8048.0 and mundo.node("Entidades/Gaviao").limite_esq == 8064.0,
		"arena do Rei aberta e mais larga que a do jacare (%s)" % [_arena_corredor.retangulo])
	mundo.park_birds()


func _nao_volta_para_o_poco() -> void:
	print("-- fase 10: a borda da entrada segura o pato")
	await comandos.hold(KEY_LEFT, 60)
	verifica.check(mundo.player().position.x >= 0.0 and mundo.player().corpo.player_state == "alive",
		"a borda segura o pato (x=%.0f)" % mundo.player().position.x)


## Sem porta: andando pelo tapete o pato entra na arena, ela fecha e o Rei fala.
func _entra_na_arena() -> void:
	mundo.reset_player(Vector2(_arena_corredor.retangulo.position.x - 40.0, _arena_corredor.portoes_entrada[0].y))
	await comandos.hold(KEY_RIGHT, 50)
	for i in 200:
		if _arena_corredor.ciclo.estado != "aberta":
			break
		await comandos.frames(1)
	verifica.check(_arena_corredor.ciclo.estado != "aberta", "andando, o pato entra na arena do Rei e ela fecha")
	var boss0: Node2D = mundo.node("Entidades/Gaviao")
	for i in 200:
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
