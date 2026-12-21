class_name SecaoConclusaoESave
extends RefCounted
## Fim de fase pela saida (D4), recorde salvo, jogar de novo, fim de jogo (D3) e teclas de debug.

## Quadros da animacao de morte ate a tela de FIM DE JOGO.
const DEATH_FRAMES := 75

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _pontuacao: int


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _flores_e_saida()
	_progresso_salvo()
	await _jogar_de_novo()
	await _morte_e_fim_de_jogo()
	await _teclas_de_debug()


func _flores_e_saida() -> void:
	print("-- flores nao concluem; a saida conclui (D4)")
	mundo.reset_player(Vector2(29, 624))
	for f in arvore.get_nodes_in_group("flor"):
		mundo.player().position = f.position
		await comandos.frames(2)
	await comandos.frames(2)
	verifica.check(Game.partida.current_collectibles == 3, "3 flores coletadas")
	verifica.check(Game.estado.game_state == "playing", "pegar as flores nao conclui a fase")
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete", "encostar na saida conclui a fase")
	verifica.check(arvore.paused, "tela de fase concluida pausa a fase")
	verifica.check(Game.partida.level_history.size() == 1, "resultado registrado")
	_pontuacao = Game.partida.level_history[0]["score"]
	verifica.check(_pontuacao >= 50 and _pontuacao <= 100, "pontuacao da fase entre 50 e 100 (veio %d)" % _pontuacao)
	verifica.check(Game.layout_menus.atual().size() == 2, "ultima fase: sem botao PROXIMA FASE")


func _progresso_salvo() -> void:
	print("-- progresso salvo")
	verifica.check(Game.partida.last_result_is_record, "primeiro resultado e recorde")
	verifica.check(Game.progresso.best.has(ArquivosTeste.FIXTURE) and Game.progresso.best[ArquivosTeste.FIXTURE]["score"] == _pontuacao,
		"recorde da fase guardado")
	verifica.check(FileAccess.file_exists(ArquivosTeste.TEST_SAVE), "arquivo de save gravado")
	var saved_best: Dictionary = Game.progresso.best.duplicate(true)
	Game.progresso.best = {}
	Game.progresso.carregar()
	verifica.check(Game.progresso.best == saved_best, "save carregado de volta igual")
	verifica.check(Game.progresso.tem_progresso(), "agora ha progresso")


func _jogar_de_novo() -> void:
	Game.acoes_menu.executar("JOGAR DE NOVO")
	await mundo.wait_level()
	verifica.check(Game.estado.in_level and Game.estado.game_state == "playing", "JOGAR NOVAMENTE recomeca a fase")
	verifica.check(Game.partida.level_history.size() == 0, "resultado anterior descartado da partida")
	verifica.check(Game.partida.current_collectibles == 0 and Game.partida.total_collectibles == 3, "flores zeradas")
	verifica.check(not Game.partida.has_checkpoint, "checkpoint zerado ao recomecar")
	await mundo.concluir()
	verifica.check(not Game.partida.last_result_is_record, "resultado pior nao e recorde")
	verifica.check(Game.progresso.best[ArquivosTeste.FIXTURE]["score"] == _pontuacao, "recorde mantido")
	Game.acoes_menu.executar("JOGAR DE NOVO")
	await mundo.wait_level()


## Pedido 2026-12-13: sem vidas, TENTAR DE NOVO volta ao ultimo checkpoint com vidas cheias,
## sem recarregar a fase (o relogio e as flores pegas continuam).
func _morte_e_fim_de_jogo() -> void:
	print("-- morte e fim de jogo: volta ao checkpoint")
	var fase_antes := arvore.current_scene
	var ponto := mundo.player().position + Vector2(-24, 0)
	Game.partida.checkpoint_pos = ponto
	Game.partida.has_checkpoint = true
	Game.partida.current_collectibles = 1
	Game.partida.player_lives = 1
	mundo.player().corpo.invulnerability_timer = 0
	mundo.player().dano.tomar_dano()
	await comandos.frames(DEATH_FRAMES)
	verifica.check(Game.estado.game_state == "gameover", "sem vidas -> FIM DE JOGO")
	verifica.check(arvore.paused, "fim de jogo pausa a fase")
	var tempo := Game.partida.level_elapsed_seconds
	Game.acoes_menu.executar("TENTAR DE NOVO")
	await comandos.frames(3)
	verifica.check(arvore.current_scene == fase_antes and Game.estado.current_level_name == ArquivosTeste.FIXTURE,
		"TENTAR DE NOVO fica na mesma fase, sem recarregar")
	verifica.check(Game.partida.player_lives == Game.partida.max_lives and Game.estado.game_state == "playing"
		and mundo.player().corpo.player_state == "alive" and mundo.player().visible, "com vidas cheias e o pato de volta")
	verifica.check(mundo.player().position.distance_to(ponto) <= 2.0, "reaparece no ultimo checkpoint (%s)" % mundo.player().position)
	verifica.check(Game.partida.current_collectibles == 1 and Game.partida.level_elapsed_seconds >= tempo,
		"as flores pegas e o relogio continuam")


func _teclas_de_debug() -> void:
	print("-- teclas de debug")
	await comandos.tecla_debug(KEY_F1)
	verifica.check(Game.partida.debug_invincible, "F1 liga invencivel")
	var lives := Game.partida.player_lives
	mundo.player().dano.tomar_dano()
	verifica.check(Game.partida.player_lives == lives, "invencivel nao perde vida")
	await comandos.tecla_debug(KEY_F1)
	verifica.check(not Game.partida.debug_invincible, "F1 de novo desliga")
	await comandos.tecla_debug(KEY_F4)
	verifica.check(Game.estado.game_state == "complete", "F4 conclui a fase")
