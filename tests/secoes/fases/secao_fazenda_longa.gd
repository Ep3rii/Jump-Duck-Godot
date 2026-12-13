class_name SecaoFazendaLonga
extends RefCounted
## O resto da fazenda longa (tools/fases/fase1_longa.py): laguinho, raposa, cipo para subir,
## degraus da descida e as licoes de caixa (carregar, pousar, arremessar, empilhar).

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
	await _laguinho_raso()
	await _cipo_e_degraus()
	await _caixa_no_murinho_e_no_paredao()
	await _arremesso_na_raposa()
	await _flor_alta_e_duas_caixas()


func _laguinho_raso() -> void:
	mundo.parar_inimigos()
	var vidas := Game.partida.max_lives
	print("-- fazenda: laguinho raso (nadar e mergulhar)")
	mundo.reset_player(Vector2(1400, 240))
	await comandos.frames(60)
	verifica.check(mundo.player().corpo.swim == "surface" and Game.partida.player_lives == vidas, "cai no laguinho e boia (%s)" % mundo.player().corpo.swim)
	var flores := Game.partida.current_collectibles
	mundo.reset_player(Vector2(1408, 278))
	await comandos.play(80, [KEY_DOWN])
	verifica.check(Game.partida.current_collectibles == flores + 1, "mergulhando pega a flor do fundo do laguinho")
	await comandos.frames(90)
	mundo.reset_player(Vector2(1460, 278))
	await comandos.play(50, [KEY_RIGHT], {2: KEY_SPACE})
	verifica.check(mundo.player().corpo.swim == "none" and mundo.player().position.y == 272.0 and mundo.player().position.x > 1472.0,
		"sai do laguinho pulando para a margem (%s)" % [mundo.player().position])


func _cipo_e_degraus() -> void:
	var vidas := Game.partida.max_lives
	print("-- fazenda: subir pelo cipo e descer pelos degraus sem dano")
	mundo.reset_player(Vector2(2030, 272))
	await comandos.play(10, [KEY_UP])
	verifica.check(mundo.player().corpo.climbing, "CIMA no pe do cipo agarra")
	await comandos.play(140, [KEY_UP])
	verifica.check(mundo.player().position.y < 200.0, "segurando CIMA sobe o cipo (y=%.0f)" % mundo.player().position.y)
	await comandos.play(40, [KEY_RIGHT])
	await comandos.frames(20)
	verifica.check(mundo.player().position.y == 160.0 and mundo.player().position.x > 2048.0, "do alto do cipo sai na beirada (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(2190, 160))
	await comandos.play(70, [KEY_RIGHT])
	await comandos.frames(40)
	verifica.check(mundo.player().position.y == 272.0 and Game.partida.player_lives == vidas,
		"da beirada ate a caixa 2 desce pelos degraus sem se machucar (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(2264, 240))  # pulando do ultimo degrau tambem nao machuca
	await comandos.play(40, [KEY_RIGHT], {2: KEY_SPACE})
	await comandos.frames(40)
	verifica.check(mundo.player().position.y == 272.0 and Game.partida.player_lives == vidas, "pulando do degrau de baixo tambem nao machuca")


func _caixa_no_murinho_e_no_paredao() -> void:
	print("-- fazenda: carregar a caixa por cima do murinho")
	var c2: Caixa = mundo.node("Itens/Caixa2")
	mundo.reset_player(Vector2(2470, 272))
	await comandos.play(80, [KEY_RIGHT])
	verifica.check(c2.position.x < 2528.0 and c2.position.y == 272.0, "empurrada, a caixa para no murinho (x=%.0f)" % c2.position.x)
	c2.position = Vector2(2488, 272)
	mundo.reset_player(Vector2(2470, 272))
	mundo.player().corpo.xscale = 1
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == c2, "PEGAR levanta a caixa")
	await comandos.play(80, [KEY_RIGHT], {2: KEY_SPACE, 18: KEY_SPACE})
	verifica.check(mundo.player().position.x > 2560.0 and mundo.player().corpo.carrying == c2, "com a caixa no colo pula o murinho (x=%.0f)" % mundo.player().position.x)
	comandos.key_event(KEY_DOWN, true)
	await comandos.press_key(KEY_X)
	comandos.key_event(KEY_DOWN, false)
	await comandos.frames(30)
	verifica.check(mundo.player().corpo.carrying == null and c2.corpo.state == "idle" and c2.position.y == 272.0 and c2.position.x > 2560.0,
		"BAIXO + PEGAR pousa a caixa do outro lado (%s)" % [c2.position])

	print("-- fazenda: paredao de 4 com a caixa")
	mundo.reset_player(Vector2(2660, 272))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 230.0, "sem a caixa o pulo duplo nao sobe o paredao (y=%.0f)" % mundo.player().position.y)
	c2.position = Vector2(2680, 272)
	mundo.reset_player(Vector2(2680, 256))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 208.0 and mundo.player().position.x > 2688.0, "de cima da caixa sobe o paredao (%s)" % [mundo.player().position])


func _arremesso_na_raposa() -> void:
	print("-- fazenda: arremessar a caixa na raposa do cercado")
	mundo.larga_caixa()
	var fox: Node2D = mundo.node("Entidades/Raposa2")
	var c3: Caixa = mundo.node("Itens/Caixa3")
	fox.position = Vector2(3070, 304)  # (parada: a caixa cai em ~3070 com o pato na beira do cercado)
	fox.start_x = 3070.0
	c3.position = Vector2(2980, 272)
	mundo.reset_player(Vector2(2964, 272))
	mundo.player().corpo.xscale = 1
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == c3, "pega a caixa 3")
	await comandos.press_key(KEY_X)
	for i in 60:
		await comandos.frames(1)
		if not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado:
			break
	verifica.check(not is_instance_valid(fox) or fox.is_queued_for_deletion() or fox.derrotado,
		"PEGAR de novo arremessa: a caixa acerta a raposa do cercado")


func _flor_alta_e_duas_caixas() -> void:
	print("-- fazenda: flor alta e paredao de 5 com duas caixas")
	var c4: Caixa = mundo.node("Itens/Caixa4")
	var c5: Caixa = mundo.node("Itens/Caixa5")
	var flores := Game.partida.current_collectibles
	mundo.reset_player(Vector2(3380, 272))
	await comandos.double_jump_right(50)
	verifica.check(Game.partida.current_collectibles == flores, "do chao a flor da laje alta nao se pega")
	c4.position = Vector2(3376, 272)
	mundo.reset_player(Vector2(3376, 256))
	await comandos.frames(2)
	# pulo duplo reto e, no alto, para a direita (de lado o pato bate na quina da laje)
	for i in 70:
		if i == 1 or i == 15:
			comandos.key_event(KEY_SPACE, true)
		if i == 24:
			comandos.key_event(KEY_RIGHT, true)
		await comandos.frames(1)
		if i == 1 or i == 15:
			comandos.key_event(KEY_SPACE, false)
		if Game.partida.current_collectibles > flores:
			break
	comandos.key_event(KEY_RIGHT, false)
	await arvore.process_frame
	await comandos.frames(40)  # (pega a flor ainda no ar: espera pousar na laje)
	verifica.check(Game.partida.current_collectibles == flores + 1 and mundo.player().position.y == 208.0,
		"de cima da caixa alcanca a laje e a flor alta (%s)" % [mundo.player().position])
	c4.position = Vector2(3606, 272)
	c5.position = Vector2(3500, 272)
	mundo.reset_player(Vector2(3606, 256))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 200.0, "com uma caixa so nao sobe o paredao de 5 (y=%.0f)" % mundo.player().position.y)
	c5.position = Vector2(3606, 256)
	await comandos.frames(20)
	verifica.check(c5.position.y == 256.0 and c5.corpo.state == "idle", "uma caixa fica empilhada em cima da outra (y=%.0f)" % c5.position.y)
	mundo.reset_player(Vector2(3606, 240))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 192.0 and mundo.player().position.x > 3616.0, "de cima das duas caixas sobe o paredao de 5 (%s)" % [mundo.player().position])
