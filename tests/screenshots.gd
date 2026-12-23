extends Node
## Tira capturas de cada tela do jogo (no tamanho da janela) para revisar o layout sem jogar.
##   godot --path . res://tests/screenshots.tscn
## (precisa de janela; nao funciona com --headless). Salva em user://screenshots/.
## Este script so orquestra: cada assunto fica em tests/capturas/ (o apoio em ApoioCapturas).

const SHOT_SAVE := "user://screenshot_save.cfg"
const SHOT_SETTINGS := "user://screenshot_settings.cfg"


func _ready() -> void:
	if get_parent() != get_tree().root or name != "Shooter":
		var driver := Node.new()
		driver.name = "Shooter"
		driver.set_script(get_script())
		driver.process_mode = Node.PROCESS_MODE_ALWAYS
		get_tree().root.add_child.call_deferred(driver)
		return
	_run.call_deferred()


func _run() -> void:
	_preparar()
	var apoio := ApoioCapturas.new(get_tree())
	# a ordem importa: a Fase 2 abre pela tela de fase concluida do tutorial. A lista mantem os
	# modulos vivos durante os await.
	var assuntos: Array[RefCounted] = [CapturasMenus.new(apoio), CapturasTutorial.new(apoio),
		CapturasCaminho.new(apoio), CapturasJacare.new(apoio), CapturasPalacio.new(apoio),
		CapturasTorre.new(apoio), CapturasTopo.new(apoio), CapturasEncerramento.new(apoio)]
	for assunto in assuntos:
		await assunto.tirar()
	for f in [SHOT_SAVE, SHOT_SETTINGS]:
		if FileAccess.file_exists(f):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	get_tree().quit()


func _preparar() -> void:
	Game.progresso.save_path = SHOT_SAVE
	Game.config.settings_path = SHOT_SETTINGS
	# animacoes da UI pelo relogio de quadros (com --fixed-fps 60 anda no ritmo do relogio real):
	# as capturas dos menus, do HUD e das caixas de texto saem iguais em toda rodada
	Game.ui.relogio_ms = _relogio_de_quadros
	# o jogo ja leu as configuracoes do jogador ao abrir (teclas trocadas, por exemplo):
	# os testes sempre usam as teclas de fabrica
	Game.mapa_teclas.teclas_padrao()
	# as falas que esperam o jogador congelariam as capturas dos chefes: passam sozinhas (a
	# captura 07g mostra uma fala esperando a tecla)
	Game.legendas.falas_automaticas = true


## ms de jogo a 60 quadros por segundo, igual em toda rodada.
func _relogio_de_quadros() -> int:
	return Engine.get_process_frames() * 1000 / 60
