class_name SecaoCutsceneInicial
extends RefCounted
## Jogo novo: a cutscene inicial roda e, pulada, abre a fase de testes.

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
	await _jogo_novo_abre_a_cutscene()
	await _espaco_avanca_as_falas()
	await _fase_ativa_depois_do_fade()


func _jogo_novo_abre_a_cutscene() -> void:
	print("-- jogo novo: cutscene inicial e depois a primeira fase")
	Game.start_new_game()
	await comandos.frames(3)
	verifica.check(Game.estado.transitioning and arvore.paused, "fade: tudo pausado durante a troca")
	await mundo.wait_room("cutscene_inicial")
	await comandos.frames(5)
	for i in 4:  # o relogio da cutscene anda no quadro de PROCESSO (com a maquina ocupada, depois da fisica)
		await arvore.process_frame
	var intro: Node2D = arvore.current_scene
	verifica.check(Game.estado.game_state == "cutscene" and not Game.estado.in_level and intro.relogio.t > 0.0, "jogo novo abre a cutscene inicial")
	verifica.check(Game.audio.musica_atual == "inicial", "a cutscene inicial tem musica propria (%s)" % Game.audio.musica_atual)
	verifica.check(RoteiroInicial.DURATION >= 34.0, "cutscene inicial com ritmo calmo (~35 s)")
	verifica.check(CenarioFazendaCutscene.CERCA_N >= 3 and CenarioFazendaCutscene.CERCA_X + CenarioFazendaCutscene.CERCA_N * 16.0 <= 300.0,
		"cerca da intro inteira (um mourao a cada 16 px) e antes da arvore")
	intro.relogio.t = RoteiroInicial.T_ENTREGA + 1.5
	await comandos.frames(2)
	verifica.check(intro.flor.posicao() != null and intro.flor.posicao().distance_to(intro.pata.posicao() + Vector2(-7, -7)) < 1.0,
		"o pato da a flor para a Pata")
	intro.relogio.t = RoteiroInicial.T_AGARRA + 0.3
	await comandos.frames(2)
	verifica.check(intro.pata.posicao().distance_to(intro.rei.posicao() + ReiGaviaoCutsceneInicial.GARRAS) < 1.0 and intro.pato.animacao() == "look_up",
		"o Rei Gaviao agarra a Pata e o pato leva um susto")
	intro.relogio.t = RoteiroInicial.T_PAIRA + 2.0
	await comandos.frames(2)
	verifica.check(intro.flor.posicao() != null and intro.flor.posicao().y == RoteiroInicial.FLOOR_Y, "a flor caiu no chao")
	intro.relogio.t = RoteiroInicial.T_CORAGEM + 1.0
	await comandos.frames(2)
	verifica.check(intro.pato.animacao() == "coragem" and intro.pato.sprite.sprite_frames.get_frame_count("coragem") == 16,
		"o pato toma coragem (animacao de 16 quadros)")


## ESPACO leva o relogio ao comeco da proxima fala; ENTER e ESC nao pulam mais a cena.
func _espaco_avanca_as_falas() -> void:
	var intro: Node2D = arvore.current_scene
	var falas := RoteiroInicial.falas()
	intro.relogio.t = falas[0].inicio + 0.5
	await comandos.press_key(KEY_ENTER)
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.sala.room == "cutscene_inicial" and intro.relogio.t < falas[1].inicio,
		"ENTER e ESC nao pulam a cutscene")
	await comandos.press_key(KEY_SPACE)
	verifica.check(Game.sala.room == "cutscene_inicial" and absf(intro.relogio.t - falas[1].inicio) < 0.1,
		"ESPACO avanca para a proxima fala (t=%.2f, esperado %.2f)" % [intro.relogio.t, falas[1].inicio])
	verifica.check(not ClassDB.class_exists("DicaPularCutscene") and not ResourceLoader.exists("res://scripts/cutscenes/comum/dica_pular_cutscene.gd"),
		"sem a dica ENTER: PULAR no canto da tela")


func _fase_ativa_depois_do_fade() -> void:
	await mundo.pular_cutscene()
	await mundo.wait_level()
	verifica.check(Game.estado.in_level and not Game.estado.transitioning, "fase ativa depois do fade")
	verifica.check(Game.estado.current_level_name == ArquivosTeste.FIXTURE, "nome da fase vem da cena")
	verifica.check(Game.partida.total_collectibles == 3, "3 flores contadas pela fase (veio %d)" % Game.partida.total_collectibles)
	verifica.check(not arvore.paused, "arvore nao pausada jogando")
	await comandos.frames(30)
	verifica.check(Game.partida.level_elapsed_seconds > 0.3, "cronometro andando")
