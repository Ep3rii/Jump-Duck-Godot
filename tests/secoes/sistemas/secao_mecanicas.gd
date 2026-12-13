class_name SecaoMecanicas
extends RefCounted
## Laboratorio de mecanicas: caixa, placa, porta, pegar/arremessar (D1/D2), cipo,
## plataforma movel, agua e laboratorio sem recorde.

const BlockScene := preload("res://scenes/block.tscn")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _caixa1: Caixa
var _caixa2: Caixa
var _placa: Node2D
var _porta: Node2D
var _raposa: Node2D


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _laboratorio_carregado()
	await _empurrar_caixa_na_placa()
	await _porta_fechada_bloqueia()
	await _pegar_e_arremessar()
	await _pousar_e_teto_baixo()
	_pausa_no_pico()
	await _cipo()
	await _plataforma_movel()
	await _agua_leva_ao_checkpoint()
	await _laboratorio_nao_salva()


## Pausa no pico (pedidos de 2026-12-13): ~0,125 s parado no alto so com o PULO segurado, sem
## mudar a altura (30 px). Soltar o PULO (ou um impulso, como o pulo duplo) quebra a pausa.
func _pausa_no_pico() -> void:
	var no := Node2D.new()
	var corpo := CorpoPato.new(no)
	var subida := _subida_ate_cair(corpo, true)
	verifica.check(subida.x == 30.0 and subida.y == CorpoPato.PICO_QUADROS + 1,
		"segurando o PULO: pausa de %d quadros no pico, altura de 30 px (subiu %.1f, parado %d)"
		% [CorpoPato.PICO_QUADROS, subida.x, subida.y])
	verifica.check(CorpoPato.PICO_QUADROS <= 8, "a pausa tem no maximo ~0,13 s (%d quadros)" % CorpoPato.PICO_QUADROS)
	subida = _subida_ate_cair(corpo, false)
	verifica.check(subida.y == 1.0, "sem segurar o PULO nao ha pausa: cai logo (%d quadro parado)" % subida.y)
	corpo.spdv = CorpoPato.SPD_PULO
	for i in 16:
		corpo.cair_com_pico(true)
	corpo.cair_com_pico(false)  # soltou o PULO no meio da pausa
	verifica.check(corpo.spdv > 0.0 and corpo.pico_restante == 0, "soltar o PULO quebra a pausa e o pato cai na hora")
	corpo.spdv = CorpoPato.SPD_PULO
	for i in 16:
		corpo.cair_com_pico(true)
	corpo.spdv = CorpoPato.SPD_PULO  # pulo duplo no meio da pausa
	corpo.cair_com_pico(true)
	verifica.check(corpo.spdv < 0.0 and corpo.pico_restante == 0, "o pulo duplo cancela a pausa do pico")
	no.free()


## Pula e conta: x = px subidos, y = quadros parados no alto ate comecar a cair.
func _subida_ate_cair(corpo: CorpoPato, segura: bool) -> Vector2:
	corpo.spdv = CorpoPato.SPD_PULO
	corpo.pico_restante = 0
	var subida := 0.0
	var parado := 0
	for i in 60:
		if corpo.spdv < 0.0:
			subida -= corpo.spdv
		corpo.cair_com_pico(segura)
		parado += 1 if corpo.spdv == 0.0 else 0
		if corpo.spdv > 0.0:
			break
	return Vector2(subida, parado)


func _laboratorio_carregado() -> void:
	print("-- laboratorio de mecanicas (Fase 4)")
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await mundo.wait_level()
	verifica.check(Game.estado.current_level_name == "laboratorio" and Game.partida.total_collectibles == 3, "laboratorio carregado")
	_caixa1 = mundo.node("Itens/Caixa1")
	_caixa2 = mundo.node("Itens/Caixa2")
	_placa = mundo.node("Mecanicas/Placa1")
	_porta = mundo.node("Mecanicas/Porta1")
	_raposa = mundo.node("Entidades/Raposa1")
	await comandos.frames(10)
	verifica.check(_caixa1.position.y == 336.0, "caixa parada no chao")
	verifica.check(not _porta.is_open, "porta comeca fechada")


func _empurrar_caixa_na_placa() -> void:
	print("-- empurrar caixa ate a placa abre a porta")
	mundo.reset_player(Vector2(80, 336))
	mundo.player().corpo.xscale = 1
	var x0 := _caixa1.position.x
	var pushed := false
	var ev := InputEventKey.new()
	ev.physical_keycode = KEY_RIGHT
	ev.pressed = true
	Input.parse_input_event(ev)
	for i in 200:
		await comandos.frames(1)
		if _caixa1.position.x >= 184.0:
			pushed = true
			break
	var up := InputEventKey.new()
	up.physical_keycode = KEY_RIGHT
	up.pressed = false
	Input.parse_input_event(up)
	await comandos.frames(3)
	verifica.check(pushed and _caixa1.position.x > x0, "pato empurra a caixa (x %.0f -> %.0f)" % [x0, _caixa1.position.x])
	verifica.check(_placa.pressed, "caixa em cima pressiona a placa")
	verifica.check(_porta.is_open, "placa abre a porta")
	_caixa1.position = Vector2(120, 336)
	mundo.reset_player(Vector2(40, 336))
	await comandos.frames(3)
	verifica.check(not _placa.pressed and not _porta.is_open, "sem peso a porta fecha")
	mundo.reset_player(Vector2(184, 336))
	await comandos.frames(3)
	verifica.check(_placa.pressed and _porta.is_open, "o pato em cima tambem pressiona")


func _porta_fechada_bloqueia() -> void:
	print("-- porta fechada bloqueia")
	mundo.reset_player(Vector2(220, 336))
	await comandos.frames(3)  # sai da placa: porta fecha
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(mundo.player().position.x <= 232.0, "nao atravessa a porta fechada (x=%.0f)" % mundo.player().position.x)


func _pegar_e_arremessar() -> void:
	print("-- pegar e arremessar (D1/D2)")
	_caixa2.position = Vector2(272, 336)
	mundo.reset_player(Vector2(256, 336))  # mascara termina em 264 = borda da caixa
	mundo.player().corpo.xscale = 1
	_porta.set_active(true)
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == _caixa2 and _caixa2.corpo.state == "carried", "X pega a caixa da frente")
	verifica.check(not _caixa2.is_in_group("solid"), "caixa carregada nao e solida")
	await comandos.frames(2)
	verifica.check(_caixa2.position.y < mundo.player().position.y - 10.0, "caixa acima da cabeca")
	_raposa.position = Vector2(330, 336)
	_raposa.start_x = 330.0
	_raposa.dir = -1
	verifica.check(_raposa.derrota_inicio() >= 0, "raposa do laboratorio tem a animacao de derrota")
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == null and _caixa2.corpo.state == "thrown", "X de novo arremessa")
	for i in 60:
		await comandos.frames(1)
		if _caixa2.corpo.state == "idle":
			break
	verifica.check(not is_instance_valid(_raposa) or _raposa.is_queued_for_deletion() or _raposa.derrotado, "caixa arremessada derrota a raposa")
	verifica.check(_caixa2.corpo.state == "idle" and _caixa2.is_in_group("solid"), "caixa pousa e volta a ser solida")


func _pousar_e_teto_baixo() -> void:
	print("-- pousar com BAIXO + X e sem espaco acima")
	mundo.reset_player(Vector2(_caixa2.position.x - 16.0, 336))
	mundo.player().corpo.xscale = 1
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == _caixa2, "pega de novo")
	var down := InputEventKey.new()
	down.physical_keycode = KEY_DOWN
	down.pressed = true
	Input.parse_input_event(down)
	await comandos.press_key(KEY_X)
	var down_up := InputEventKey.new()
	down_up.physical_keycode = KEY_DOWN
	down_up.pressed = false
	Input.parse_input_event(down_up)
	await comandos.frames(5)
	verifica.check(mundo.player().corpo.carrying == null and _caixa2.corpo.state == "idle", "BAIXO + X pousa a caixa")
	verifica.check(absf(_caixa2.position.x - (mundo.player().position.x + 16.0)) < 1.0 and _caixa2.position.y == 336.0,
		"pousada logo a frente, no chao")
	var teto := BlockScene.instantiate()
	teto.position = Vector2(_caixa2.position.x - 40.0, 336.0 - 18.0)  # bloco 2 px acima da cabeca
	teto.tiles_w = 3
	arvore.current_scene.add_child(teto)
	mundo.reset_player(Vector2(_caixa2.position.x - 16.0, 336))
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == null, "sem espaco acima da cabeca nao pega")
	teto.queue_free()
	await comandos.frames(4)
	# (o X recusado nao fica guardado: tirar o teto nao faz o pato pegar a caixa depois)
	verifica.check(mundo.player().corpo.carrying == null and _caixa2.corpo.state == "idle", "sem espaco acima nao pega: a caixa fica no chao")


func _cipo() -> void:
	print("-- cipo")
	mundo.reset_player(Vector2(448, 336))
	await comandos.hold(KEY_UP, 130)
	verifica.check(mundo.player().corpo.climbing, "CIMA no cipo escala")
	verifica.check(mundo.player().position.y == 288.0, "para no topo do cipo (y=%.1f)" % mundo.player().position.y)
	await comandos.hold(KEY_RIGHT, 25)
	await comandos.frames(20)
	verifica.check(not mundo.player().corpo.climbing and mundo.player().position.y == 288.0 and mundo.player().position.x > 460.0,
		"sai andando para a plataforma de cima (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(448, 288))  # em pe no topo do cipo
	mundo.player().corpo.climbing = false
	await comandos.frames(2)
	await comandos.hold(KEY_DOWN, 20)
	verifica.check(mundo.player().position.y > 300.0, "BAIXO no topo desce o cipo (y=%.1f)" % mundo.player().position.y)
	mundo.reset_player(Vector2(448, 320))
	mundo.player().corpo.climbing = true
	await comandos.frames(1)
	await comandos.press_key(KEY_SPACE)
	await comandos.frames(2)
	verifica.check(not mundo.player().corpo.climbing and mundo.player().corpo.spdv < 0.0, "PULO solta do cipo")


func _plataforma_movel() -> void:
	print("-- plataforma movel")
	var plat: Node2D = mundo.node("Mecanicas/PlataformaMovel")
	for i in 400:  # espera a plataforma voltar ao inicio
		await comandos.frames(1)
		if plat._t == 0.0 and plat._wait > 0:
			break
	mundo.reset_player(Vector2(plat.position.x + 24.0, 288))
	var px0 := mundo.player().position.x
	var plat_x0 := plat.position.x
	await comandos.frames(plat._wait + 80)
	var moved := plat.position.x - plat_x0
	verifica.check(moved > 20.0, "plataforma anda (%.1f px)" % moved)
	verifica.check(absf((mundo.player().position.x - px0) - moved) < 1.5 and mundo.player().position.y == 288.0,
		"leva o pato junto (pato %.1f, plataforma %.1f)" % [mundo.player().position.x - px0, moved])


func _agua_leva_ao_checkpoint() -> void:
	print("-- agua do laboratorio leva ao checkpoint")
	mundo.reset_player(Vector2(504, 288))
	await comandos.frames(2)
	verifica.check(Game.partida.has_checkpoint, "checkpoint do laboratorio ativo")
	mundo.reset_player(Vector2(620, 336))
	await comandos.frames(3)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1 and mundo.player().position.distance_to(Vector2(504, 288)) < 4.0,
		"cair na agua custa 1 vida e volta ao checkpoint")


func _laboratorio_nao_salva() -> void:
	print("-- laboratorio nao salva progresso")
	var best_before: Dictionary = Game.progresso.best.duplicate(true)
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete", "saida do laboratorio conclui")
	verifica.check(Game.progresso.best == best_before and not Game.progresso.best.has("laboratorio"), "nenhum recorde gravado")
