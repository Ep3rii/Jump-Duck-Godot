class_name SecaoCaixaAtordoa
extends RefCounted
## Luta final: a caixa arremessada ATORDOA o Rei (ele despenca e fica tonto no chao) e nao tira
## vida; o pisao continua sendo o golpe. Depois de um atordoamento por caixa, so outra caixa o
## derruba quando ele voltar a atacar (sem laco infinito).

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var espera_chefe: EsperaChefeTeste
var _rei: Node2D
var _caixa: Node2D
var _hp_inicial: int


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	espera_chefe = contexto.espera_chefe


func rodar(rei: Node2D, caixa: Node2D) -> void:
	_rei = rei
	_caixa = caixa
	await _derruba_em_cada_ataque()
	await _sem_laco_infinito()
	await _pisao_continua_sendo_o_golpe()


func _derruba_em_cada_ataque() -> void:
	print("-- luta final: a caixa atordoa o Rei")
	_hp_inicial = _rei.hp
	var linha0: int = _rei.vida.nivel_dano()
	for st: String in ["voo", "aviso", "mergulho", "subida", "investida"]:
		await _derruba_no_estado(st, linha0)


## Arremessa a caixa no Rei no estado 'st': ele despenca atordoado sem perder vida e pousa tonto.
func _derruba_no_estado(st: String, linha0: int) -> void:
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(370, 151) if st == "investida" else ArenaFinalTeste.ponto(370, 98)
	_rei.corpo.dir = 1
	_rei.ciclo.force_state(st, 999)
	_rei.corpo.vel = Vector2(1.5, 0) if st == "investida" else (Vector2(0, 2) if st == "mergulho" else Vector2.ZERO)
	var n0: int = _rei.corpo.atordoado_por_caixa
	mundo.reset_player(ArenaFinalTeste.ponto(300, 160))
	_caixa.position = _rei.position + Vector2(-10, 8)
	_caixa.corpo.state = "thrown"
	_caixa.corpo.carrier = null
	_caixa.acerto.acertado = null  # (como num arremesso novo)
	_caixa.corpo.vel = Vector2(3.5, -1)
	var caiu := false
	var seguro := true
	for i in 4:
		await comandos.frames(1)
		if _rei.corpo.state == "caindo":
			caiu = true
			seguro = seguro and not _rei.harmful() and not _rei.vida.pode_levar_golpe()
	verifica.check(caiu and _rei.corpo.atordoado_por_caixa == n0 + 1 and _rei.hp == _hp_inicial and Game.partida.boss_hp == _hp_inicial
		and _rei.vida.nivel_dano() == linha0 and _caixa.corpo.vel.x < 0.0,
		"caixa no Rei no '%s': ele despenca atordoado, sem perder vida, e a caixa quica (%s)" % [st, _rei.corpo.state])
	verifica.check(seguro, "caindo ele nao machuca nem pode ser pisado ('%s')" % st)
	var pousou: bool = await espera_chefe.wait_boss(_rei, "atordoado", 90)
	await comandos.frames(1)
	verifica.check(pousou and _rei.position.y <= 152.0 + ArenaFinalTeste.OY and _rei.stompable,
		"e pousa tonto (no chao ou num meio-bloco), pronto para o pisao (y=%.0f)" % _rei.position.y)


func _sem_laco_infinito() -> void:
	# laco: logo depois de um atordoamento por caixa, outra caixa so quica ate ele voltar a atacar
	_rei.corpo.state = "subida"
	verifica.check(_rei.acerto_de_caixa(_caixa) == "quicou" and _rei.corpo.state == "subida", "logo depois, outra caixa so quica (subida)")
	_rei.corpo.state = "voo"
	verifica.check(_rei.acerto_de_caixa(_caixa) == "quicou" and not _rei.queda_caixa.caixa_atordoa(), "e no voo de volta tambem")
	_rei.corpo.timer = 0
	await comandos.frames(1)
	verifica.check(_rei.corpo.state == "aviso" and _rei.queda_caixa.caixa_atordoa(), "quando ele volta a atacar a caixa volta a atordoar")
	for st in ["fala", "transicao"]:
		_rei.ciclo.force_state(st, 999)
		verifica.check(_rei.acerto_de_caixa(_caixa) == "", "nas falas e na troca de etapa a caixa atravessa ('%s')" % st)


func _pisao_continua_sendo_o_golpe() -> void:
	# o pisao continua sendo o golpe: 2 pisoes no atordoado pela caixa e ele levanta voo
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(370, 98)
	_rei.ciclo.force_state("voo", 999)
	_caixa.position = _rei.position + Vector2(-10, 8)
	_caixa.corpo.state = "thrown"
	_caixa.acerto.acertado = null
	_caixa.corpo.vel = Vector2(3.5, -1)
	await espera_chefe.wait_boss(_rei, "atordoado", 90)
	mundo.reset_player(Vector2(_rei.position.x, _rei.position.y - 34.0))
	mundo.player().corpo.spdv = 2.0
	await comandos.frames(12)
	verifica.check(_rei.hp == _hp_inicial - 1 and Game.partida.boss_hp == _hp_inicial - 1, "pisao no Rei atordoado pela caixa tira 1 (hp %d)" % _rei.hp)
	await comandos.frames(45)
	mundo.reset_player(Vector2(_rei.position.x, _rei.position.y - 34.0))
	mundo.player().corpo.spdv = 2.0
	await comandos.frames(12)
	verifica.check(_rei.hp == _hp_inicial - 2 and _rei.corpo.state == "subida", "2o pisao: ele levanta voo (hp %d, %s)" % [_rei.hp, _rei.corpo.state])
	_rei.reiniciar_luta()
	verifica.check(_rei.corpo.caixa_pronta, "reiniciar a luta libera a caixa de novo")
	_rei.hp = _hp_inicial
	Game.partida.boss_hp = _hp_inicial
	_rei.corpo.stage = 1
	await comandos.frames(20)
	_caixa.position = ArenaFinalTeste.ponto(270, 160)
	_caixa.corpo.vel = Vector2.ZERO
	_caixa.corpo.state = "idle"
