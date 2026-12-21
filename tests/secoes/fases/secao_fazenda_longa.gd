class_name SecaoFazendaLonga
extends RefCounted
## O resto da fazenda (tools/fases/fase1_longa.py): laguinho, as licoes de caixa (carregar,
## pousar, arremessar) e a lombada da ultima flor.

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
	await _caixa_no_murinho_e_no_paredao()
	await _arremesso_na_raposa()
	await _caixas_empilham()
	await _lombada_da_ultima_flor()


func _laguinho_raso() -> void:
	mundo.parar_inimigos()
	var vidas := Game.partida.max_lives
	print("-- fazenda: laguinho raso (nadar e mergulhar)")
	mundo.reset_player(Vector2(1400, 240))
	await comandos.frames(60)
	verifica.check(mundo.player().corpo.swim == "surface" and Game.partida.player_lives == vidas, "cai no laguinho e boia (%s)" % mundo.player().corpo.swim)
	verifica.check(mundo.flores_debaixo_dagua() == 0, "sem flor no fundo do laguinho")
	mundo.reset_player(Vector2(1460, 278))
	await comandos.play(50, [KEY_RIGHT], {2: KEY_SPACE})
	verifica.check(mundo.player().corpo.swim == "none" and mundo.player().position.y == 272.0 and mundo.player().position.x > 1472.0,
		"sai do laguinho pulando para a margem (%s)" % [mundo.player().position])


func _caixa_no_murinho_e_no_paredao() -> void:
	print("-- fazenda: carregar a caixa por cima do murinho")
	var c2: Caixa = mundo.node("Itens/Caixa2")
	mundo.reset_player(Vector2(1958, 272))
	await comandos.play(80, [KEY_RIGHT])
	verifica.check(c2.position.x < 2016.0 and c2.position.y == 272.0, "empurrada, a caixa para no murinho (x=%.0f)" % c2.position.x)
	c2.position = Vector2(1976, 272)
	mundo.reset_player(Vector2(1958, 272))
	mundo.player().corpo.xscale = 1
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == c2, "PEGAR levanta a caixa")
	await comandos.play(80, [KEY_RIGHT], {2: KEY_SPACE, 18: KEY_SPACE})
	verifica.check(mundo.player().position.x > 2048.0 and mundo.player().corpo.carrying == c2, "com a caixa no colo pula o murinho (x=%.0f)" % mundo.player().position.x)
	comandos.key_event(KEY_DOWN, true)
	await comandos.press_key(KEY_X)
	comandos.key_event(KEY_DOWN, false)
	await comandos.frames(30)
	verifica.check(mundo.player().corpo.carrying == null and c2.corpo.state == "idle" and c2.position.y == 272.0 and c2.position.x > 2048.0,
		"BAIXO + PEGAR pousa a caixa do outro lado (%s)" % [c2.position])

	print("-- fazenda: paredao de 4 com a caixa")
	mundo.reset_player(Vector2(2148, 272))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 230.0, "sem a caixa o pulo duplo nao sobe o paredao (y=%.0f)" % mundo.player().position.y)
	c2.position = Vector2(2168, 272)
	mundo.reset_player(Vector2(2168, 256))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 208.0 and mundo.player().position.x > 2176.0, "de cima da caixa sobe o paredao (%s)" % [mundo.player().position])


func _arremesso_na_raposa() -> void:
	print("-- fazenda: arremessar a caixa na raposa do cercado")
	mundo.larga_caixa()
	var fox: Node2D = mundo.node("Entidades/Raposa2")
	var c3: Caixa = mundo.node("Itens/Caixa3")
	fox.position = Vector2(2558, 304)  # (parada: a caixa cai em ~2558 com o pato na beira do cercado)
	fox.start_x = 2558.0
	c3.position = Vector2(2468, 272)
	mundo.reset_player(Vector2(2452, 272))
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


## A fazenda nao pede mais duas caixas, mas elas continuam empilhando (usado nas fases seguintes).
func _caixas_empilham() -> void:
	print("-- caixas: uma em cima da outra")
	mundo.larga_caixa()
	var de_baixo: Caixa = mundo.node("Itens/Caixa3")
	var de_cima: Caixa = mundo.node("Itens/Caixa2")
	de_baixo.position = Vector2(2420, 272)
	de_cima.position = Vector2(2420, 250)
	await comandos.frames(20)
	verifica.check(de_cima.position.y == 256.0 and de_cima.corpo.state == "idle",
		"uma caixa fica empilhada em cima da outra (y=%.0f)" % de_cima.position.y)


func _lombada_da_ultima_flor() -> void:
	print("-- fazenda: lombada de 3 com a ultima flor")
	mundo.larga_caixa()
	var flores := Game.partida.current_collectibles
	mundo.reset_player(Vector2(2828, 272))
	await comandos.double_jump_right(50)
	verifica.check(mundo.player().position.y == 224.0 and Game.partida.current_collectibles == flores + 1,
		"pulo duplo sobe a lombada e pega a flor (%s)" % [mundo.player().position])
