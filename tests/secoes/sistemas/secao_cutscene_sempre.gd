class_name SecaoCutsceneSempre
extends RefCounted
## Entradas na fase 1 pelo menu (sempre com a cutscene) e recomecos (sem ela).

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
	await _fazenda_pelo_menu()
	await _outra_fase_pelo_menu()


func _fazenda_pelo_menu() -> void:
	print("-- fase 1 pelo menu sempre passa pela cutscene; recomecar nao")
	Game.go_to_menu()
	await mundo.wait_room("menu")
	Game.progresso.unlocked_count = maxi(Game.progresso.unlocked_count, 2)
	Game.estado.game_state = "levels"
	Game.estado.ui_selection = 0
	await comandos.press_key(KEY_ENTER)
	await mundo.wait_room("cutscene_inicial")
	verifica.check(Game.sala.room == "cutscene_inicial" and Game.estado.game_state == "cutscene", "FASES > fazenda abre a cutscene inicial")
	await comandos.frames(10)
	arvore.current_scene.relogio.t = 1.0  # (so pula depois de 0,5 s de cutscene)
	await comandos.press_key(KEY_ENTER)
	await mundo.wait_level()
	verifica.check(Game.estado.current_level_name == "tutorial", "pulando a cutscene entra na fazenda")
	Game.estado.game_state = "pause"
	Game.acoes_menu.executar("RECOMEÇAR")
	await mundo.wait_level()
	verifica.check(Game.sala.room == "tutorial" and Game.estado.game_state == "playing", "RECOMEÇAR na fazenda vai direto, sem cutscene")
	Game.estado.game_state = "gameover"
	Game.acoes_menu.executar("TENTAR DE NOVO")
	await mundo.wait_level()
	verifica.check(Game.sala.room == "tutorial", "TENTAR DE NOVO na fazenda vai direto, sem cutscene")


func _outra_fase_pelo_menu() -> void:
	Game.go_to_menu()
	await mundo.wait_room("menu")
	Game.estado.game_state = "levels"
	Game.estado.ui_selection = 1
	await comandos.press_key(KEY_ENTER)
	var passou_na_cutscene := false
	for i in 180:
		await comandos.frames(1)
		passou_na_cutscene = passou_na_cutscene or Game.sala.room == "cutscene_inicial"
		if Game.estado.in_level and not Game.estado.transitioning and mundo.player() != null:
			break
	verifica.check(Game.estado.current_level_name == "fase1" and not passou_na_cutscene, "FASES > outra fase entra direto, sem cutscene")
	Game.go_to_menu()
	await mundo.wait_room("menu")
