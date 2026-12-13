class_name SecaoPausaEDano
extends RefCounted
## Pausa de verdade, despausar sem pular, dano com recuo e dano de queda.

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
	await _pausa_real()
	await _despausar_sem_pular()
	await _dano_com_recuo()
	await _queda_e_pulo_duplo()


func _pausa_real() -> void:
	print("-- pausa real")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "pause", "ESC pausa a fase")
	verifica.check(arvore.paused, "arvore pausada")
	verifica.check(Game.layout_menus.atual().map(func(r): return r["label"]).has("RECOMEÇAR"),
		"pausa tem REINICIAR FASE")
	var p_pos := mundo.player().position
	var r_pos := mundo.raposa().position
	var t := Game.partida.level_elapsed_seconds
	await comandos.frames(30)
	verifica.check(mundo.raposa().position == r_pos, "raposa parada na pausa")
	verifica.check(mundo.player().position == p_pos, "jogador parado na pausa")
	verifica.check(is_equal_approx(Game.partida.level_elapsed_seconds, t), "cronometro parado na pausa")


func _despausar_sem_pular() -> void:
	print("-- despausar com ESPACO nao pula")
	Game.estado.ui_selection = 0  # CONTINUAR
	var y0 := mundo.player().position.y
	await comandos.press_key(KEY_SPACE)
	verifica.check(Game.estado.game_state == "playing", "ESPACO em CONTINUAR volta ao jogo")
	await comandos.frames(10)
	verifica.check(mundo.player().position.y == y0, "pato continua no chao (y %.1f -> %.1f)" % [y0, mundo.player().position.y])
	await comandos.press_key(KEY_SPACE)
	await comandos.frames(3)
	verifica.check(mundo.player().position.y < y0, "ESPACO depois disso pula normalmente")
	await comandos.frames(60)


func _dano_com_recuo() -> void:
	print("-- dano nao congela no ar e tem recuo")
	mundo.reset_player(Vector2(200, 560))
	await comandos.frames(1)
	var x_before := mundo.player().position.x
	mundo.player().dano.tomar_dano(x_before - 10.0)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "perdeu 1 vida")
	await comandos.frames(15)
	verifica.check(mundo.player().position.x > x_before, "recuo para longe da fonte do dano")
	await comandos.frames(40)
	verifica.check(mundo.player().position.y == 624.0, "caiu ate o chao durante o dano (y=%.1f)" % mundo.player().position.y)
	verifica.check(mundo.player().corpo.player_state == "alive", "voltou ao estado normal")


func _queda_e_pulo_duplo() -> void:
	print("-- dano de queda e pulo duplo")
	mundo.reset_player(Vector2(100, 470))  # queda livre de 154 px
	await comandos.frames(90)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "queda de 154 px machuca")
	mundo.reset_player(Vector2(100, 494))  # cai 80, pulo duplo, cai mais ~80
	for i in 200:
		await comandos.frames(1)
		if mundo.player().position.y >= 574.0:
			break
	await comandos.press_key(KEY_SPACE)
	await comandos.frames(90)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "pulo duplo no meio da queda evita o dano")
