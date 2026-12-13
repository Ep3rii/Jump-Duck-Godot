class_name SecaoFazendaAnimais
extends RefCounted
## Fazenda: animais que conversam, plantacoes e a porteira que saiu da fase 2.

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _vaca: Node2D


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre


func rodar() -> void:
	await _vaca_conversa()
	await _fala_longa_e_fase1()


func _vaca_conversa() -> void:
	print("-- fazenda: animais que conversam, plantacoes e porteira")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await mundo.wait_level()
	for e in arvore.get_nodes_in_group("enemy"):
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)
	var bichos := arvore.get_nodes_in_group("falante")
	verifica.check(bichos.size() == 6 and bichos.all(func(b): return b.falas.size() >= 2),
		"tutorial com 6 animais, cada um com falas (%d)" % bichos.size())
	var plantas := arvore.get_nodes_in_group("sombra_cenario").size()
	verifica.check(mundo.node("Decoracao/Repolho1") != null and mundo.node("Decoracao/Espantalho1") != null, "plantacoes e espantalho na fazenda")
	_vaca = mundo.node("Animais/Vaca")
	mundo.reset_player(_vaca.position + Vector2(-20, 0))
	await comandos.frames(5)
	# perto e calculado no _process do bicho: com o jogo pesado, os 5 quadros de fisica podem
	# cair dentro de um quadro de processo so; espera 2 quadros de processo tambem
	await arvore.process_frame
	await arvore.process_frame
	verifica.check(_vaca.perto and _vaca.fala_atual == -1 and not _vaca.is_showing(), "perto da vaca: ela espera a conversa")
	await comandos.press_key(KEY_UP)
	await comandos.frames(15)
	verifica.check(_vaca.fala_atual == 0 and _vaca.is_showing() and _vaca._lines()[0].begins_with("MUUU"),
		"CIMA conversa: primeira fala no balao")
	verifica.check(mundo.player().arte.sprite.animation != "look_up", "perto do animal CIMA nao vira olhar")
	await comandos.press_key(KEY_UP)
	await comandos.frames(5)
	verifica.check(_vaca.fala_atual == 1, "CIMA de novo: proxima fala")
	mundo.reset_player(_vaca.position + Vector2(-120, 0))
	await comandos.frames(20)
	verifica.check(not _vaca.perto and _vaca.fala_atual == -1 and not _vaca.is_showing(), "afastou: a conversa recomeca")


func _fala_longa_e_fase1() -> void:
	# frase longa sem '|' quebra dentro do balao (o mesmo corte das placas)
	var falas_antes: Array = _vaca.falas
	_vaca.falas = ["MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU MUUU", "OI"]
	_vaca.fala_atual = 0
	var cabem := true
	for l: String in _vaca._lines():
		cabem = cabem and TextoCaixa.largura(l) <= _vaca.LARGURA_BALAO
	verifica.check(_vaca._lines().size() >= 2 and _vaca._lines()[0].begins_with("MUUU") and cabem,
		"fala longa do bicho quebra em linhas dentro do balao (%d)" % _vaca._lines().size())
	_vaca.falas = falas_antes
	_vaca.fala_atual = -1

	Game.room_goto("fase1")
	await mundo.wait_level()
	verifica.check(arvore.current_scene.get_node_or_null("Mecanicas/Porta1") == null, "fase 2: a porteira saiu (porta so na torre)")
	verifica.check(arvore.get_nodes_in_group("falante").size() >= 2, "animais na parte da fazenda da fase 2")
