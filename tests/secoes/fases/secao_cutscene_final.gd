class_name SecaoCutsceneFinal
extends RefCounted
## Cutscene final: encontro com a Pata, buque pelas flores, creditos com FIM e ESPACO que avanca fala a fala.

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
	await _cutscene_e_creditos()
	await _espaco_avanca_ate_os_creditos()


func _cutscene_e_creditos() -> void:
	print("-- cutscene final")
	Game.acoes_menu.executar("VER O FINAL")
	await mundo.wait_room("cutscene_final")
	await comandos.frames(5)
	var scene: Node2D = arvore.current_scene
	verifica.check(Game.estado.game_state == "cutscene" and not arvore.paused and not Game.estado.in_level,
		"cutscene rodando (sem HUD nem pausa)")
	verifica.check(Game.audio.musica_atual == "final", "a cutscene final tem musica propria (%s)" % Game.audio.musica_atual)
	var x0: float = scene.pato.x()
	await comandos.frames(30)
	verifica.check(scene.relogio.t > 0.3 and scene.pato.x() > x0, "o pato entra andando")
	verifica.check(scene.aves.passagens_vistas() == 0, "no comeco o ceu esta vazio")
	scene.relogio.t = 8.0
	await comandos.frames(2)
	verifica.check(scene.pata.x() == RoteiroFinal.PATA_STOP_X and scene.pato.x() == RoteiroFinal.DUCK_STOP_X,
		"o pato e a Pata se encontram")
	verifica.check(scene.aves.passagens_vistas() == 1, "as aves soltas passam ao fundo no encontro")
	var fl := Game.progresso.flores_colhidas()
	verifica.check(scene.buque.nivel == Pontuacao.buque_nivel(fl.x, fl.y), "buque pelas flores colhidas (%d de %d -> %d)" % [fl.x, fl.y, scene.buque.nivel])
	verifica.check(Pontuacao.buque_nivel(0, 40) == 0 and Pontuacao.buque_nivel(5, 40) == 1 and Pontuacao.buque_nivel(20, 40) == 2
		and Pontuacao.buque_nivel(39, 40) == 2 and Pontuacao.buque_nivel(40, 40) == 3,
		"nenhuma flor, uma flor, buque pequeno (metade) e buque grande (todas)")
	verifica.check(scene.ceu.sunset() > 0.2 and scene.ceu.sunset() < 1.0, "o sol esta se pondo")
	scene.relogio.t = RoteiroFinal.DURATION - 0.05
	await mundo.wait_room("menu")
	await comandos.frames(3)
	verifica.check(Game.estado.game_state == "credits" and Game.estado.credits_after_ending, "no fim vao os creditos com FIM")
	verifica.check(Game.progresso.zerado, "ver a cutscene final conta como zerar o jogo (libera FASES)")
	await comandos.press_key(KEY_ESCAPE)
	verifica.check(Game.estado.game_state == "main" and not Game.estado.credits_after_ending, "ESC volta ao menu principal")


func _espaco_avanca_ate_os_creditos() -> void:
	Game.play_ending()
	await mundo.wait_room("cutscene_final")
	await comandos.frames(45)
	await comandos.press_key(KEY_ENTER)
	verifica.check(Game.sala.room == "cutscene_final", "ENTER nao pula a cutscene final")
	await mundo.pular_cutscene()
	await mundo.wait_room("menu")
	await comandos.frames(3)
	verifica.check(Game.estado.game_state == "credits", "ESPACO, fala a fala, leva aos creditos")
	Game.estado.game_state = "main"
	Game.estado.credits_after_ending = false
