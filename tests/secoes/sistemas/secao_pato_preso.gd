class_name SecaoPatoPreso
extends RefCounted
## O pato nunca fica preso embaixo ou dentro de uma caixa (pedido 2026-12-21). Cada caso foi
## reproduzido antes da correcao; no pior (arremesso colado na parede) ele nao andava mais.

const Solids := preload("res://scripts/nucleo/solids.gd")
const CHAO := 272.0  # y do pe no trecho plano da fazenda
const PAREDE_X := 2008.0  # pato encostado no murinho da caixa (coluna 126)

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _caixa: Caixa


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	print("-- pato e caixa: nunca preso")
	Game.estado.game_state = "playing"
	Game.room_goto("tutorial")
	await mundo.wait_level()
	mundo.parar_inimigos()
	_caixa = mundo.node("Itens/Caixa3")
	await _arremesso_colado_na_parede()
	await _caixa_cai_em_cima()
	await _reaparece_dentro_da_caixa()
	await _sem_lugar_em_volta()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _sobreposto() -> bool:
	return Solids.hits(Solids.snapshot(arvore), mundo.player().get_mask())


func _anda(tecla: Key) -> float:
	var antes := mundo.player().position.x
	await comandos.hold(tecla, 30)
	return absf(mundo.player().position.x - antes)


func _arremesso_colado_na_parede() -> void:
	mundo.reset_player(Vector2(PAREDE_X, CHAO))
	mundo.player().corpo.xscale = 1
	_caixa.position = Vector2(PAREDE_X - 28.0, CHAO)
	await comandos.frames(2)
	_caixa.pick_up(mundo.player())
	mundo.player().corpo.carrying = _caixa
	await comandos.press_key(KEY_X)
	await comandos.frames(60)
	var sobreposto := _sobreposto()
	var andou := await _anda(KEY_LEFT)
	verifica.check(not sobreposto and andou > 30.0,
		"arremesso colado na parede: a caixa para na cabeca e o pato sai andando (%.0f px)" % andou)


func _caixa_cai_em_cima() -> void:
	var presos := []
	for vx: float in [0.0, 1.0, 2.0, 3.5]:
		mundo.reset_player(Vector2(1700, CHAO))
		_caixa.position = Vector2(1700.0 - vx * 18.0, CHAO - 40.0)
		_caixa.corpo.vel = Vector2(vx, -1.0)
		_caixa.corpo.state = "thrown"
		_caixa.remove_from_group("solid")
		await comandos.frames(70)
		var livre := not _sobreposto()
		var direita := await _anda(KEY_RIGHT)
		if not livre or direita < 30.0:
			presos.append([vx, direita])
	verifica.check(presos.is_empty(), "caixa caindo por cima, em 4 velocidades, nunca envolve o pato (%s)" % [presos])


func _reaparece_dentro_da_caixa() -> void:
	_caixa.reset_to_start()
	_caixa.position = Vector2(1032, 240)
	Game.partida.set_checkpoint(Vector2(1032, 240))
	mundo.player().dano.reaparecer(false)
	await comandos.frames(4)
	verifica.check(not _sobreposto() and mundo.player().position.distance_to(Vector2(1032, 240)) <= DesencravePato.ALCANCE,
		"reaparecer num checkpoint ocupado por uma caixa: sai para o lado ou para cima dela (%s)" % [mundo.player().position])
	_caixa.reset_to_start()


## Sem lugar livre a resposta e sempre a mesma: a caixa vai embora; sem caixa, 1 vida e checkpoint.
func _sem_lugar_em_volta() -> void:
	var corpo := mundo.player().corpo
	var vezes := [0]
	var solidos_antes := mundo.player().colisao.solidos
	var tudo_fechado := FakeSolido.new()
	var modulo := DesencravePato.new(corpo, mundo.player().colisao, func(_perde: bool) -> void: vezes[0] += 1)
	mundo.reset_player(Vector2(1700, CHAO))
	mundo.player().colisao.solidos = [[tudo_fechado], []]
	var sem_caixa := modulo.verificar()
	_caixa.position = Vector2(1700, CHAO)
	mundo.player().colisao.solidos = [[tudo_fechado, _caixa], []]
	var com_caixa := modulo.verificar()
	mundo.player().colisao.solidos = solidos_antes
	tudo_fechado.free()
	verifica.check(sem_caixa == DesencravePato.Resultado.PERDEU_VIDA and vezes[0] == 1,
		"preso no terreno sem saida: perde 1 vida e reaparece")
	verifica.check(com_caixa == DesencravePato.Resultado.DEVOLVEU_CAIXA and _caixa.position == _caixa.corpo.inicio,
		"preso por uma caixa sem saida: ela volta ao inicio")
	await comandos.frames(2)
