class_name SecaoFaseFinalGolpes
extends RefCounted
## Fase final: quando o pisao vale, 1 golpe por ataque, caixa no Rei atordoado e o
## atordoado que aceita golpe. A caixa que atordoa fica em SecaoCaixaAtordoa.

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _caixa_atordoa: SecaoCaixaAtordoa
var _rei: Node2D


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	_caixa_atordoa = SecaoCaixaAtordoa.new(contexto)


func rodar(rei: Node2D) -> void:
	_rei = rei
	await _pisao_pairando()
	await _pisao_na_investida()
	await _pisao_no_mergulho_e_atordoado()
	await _caixa_no_atordoado()
	_atordoado_aceita_golpe()


func _pisao_pairando() -> void:
	print("-- pisao: vale nos ataques e no atordoado, nao com ele pairando no alto")
	_rei.position = ArenaFinalTeste.ponto(370, 90)
	_rei.ciclo.force_state("aviso", 999)
	mundo.reset_player(ArenaFinalTeste.ponto(370, 50))
	mundo.player().corpo.spdv = 3.0
	await comandos.frames(25)
	verifica.check(_rei.hp == 10 and Game.partida.player_lives == Game.partida.max_lives - 1, "pular nele pairando (aviso) machuca o pato")
	for st in ["voo", "subida"]:
		_rei._hurt_until = -1
		_rei.position = ArenaFinalTeste.ponto(370, 90)
		_rei.ciclo.force_state(st, 999)
		mundo.reset_player(ArenaFinalTeste.ponto(370, 66))
		mundo.player().corpo.spdv = 4.0
		await comandos.frames(2)
		var pisavel: bool = _rei.stompable
		await comandos.frames(20)
		verifica.check(not pisavel and _rei.hp == 10 and Game.partida.player_lives == Game.partida.max_lives - 1,
			"no '%s' (no alto) nao da para pisar: o pato se machuca" % st)


func _pisao_na_investida() -> void:
	# pisar durante a investida tira 1 e ele recua
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(370, 151)
	_rei.corpo.dir = 1
	_rei.ciclo.force_state("investida", 999)
	_rei.corpo.vel = Vector2(4.5, 0)
	mundo.reset_player(ArenaFinalTeste.ponto(372, 138))
	mundo.player().corpo.spdv = 4.0
	await comandos.frames(6)
	verifica.check(_rei.hp == 9 and _rei.corpo.state == "subida" and _rei.corpo.golpe_no_ataque and Game.partida.player_lives == Game.partida.max_lives,
		"pisar na investida tira 1 e ele levanta voo (hp %d, %s)" % [_rei.hp, _rei.corpo.state])
	verifica.check(_rei.corpo.dives_left == _rei.ritmo.dives(), "pisar na investida recomeca a serie de mergulhos")
	_rei.corpo.state = "mergulho"
	_rei._hurt_until = -1
	verifica.check(not _rei.vida.pode_levar_golpe(), "so 1 golpe por ataque fora do atordoado")
	_rei.hit(1)
	verifica.check(_rei.hp == 9, "um 2o golpe no mesmo ataque nao conta")
	_rei.corpo.state = "voo"
	_rei.corpo.timer = 0
	await comandos.frames(1)
	verifica.check(_rei.corpo.state == "aviso" and not _rei.corpo.golpe_no_ataque, "o ataque seguinte volta a aceitar 1 golpe")


func _pisao_no_mergulho_e_atordoado() -> void:
	# pisar durante o mergulho tira 1
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(370, 100)
	_rei.corpo.vel = Vector2(0, 4)
	_rei.ciclo.force_state("mergulho", 999)
	var mergulhos: int = _rei.corpo.dives_left
	mundo.reset_player(ArenaFinalTeste.ponto(370, 87))
	mundo.player().corpo.spdv = 6.0
	await comandos.frames(4)
	verifica.check(_rei.hp == 8 and _rei.corpo.state == "subida" and _rei.corpo.dives_left == mergulhos - 1 and Game.partida.player_lives == Game.partida.max_lives,
		"pisar no mergulho tira 1 (hp %d, %s, mergulhos %d -> %d)" % [_rei.hp, _rei.corpo.state, mergulhos, _rei.corpo.dives_left])
	_rei.hp = 10
	Game.partida.boss_hp = 10
	await comandos.frames(45)
	_rei.position = ArenaFinalTeste.ponto(370, 152)
	_rei.ciclo.force_state("atordoado", 999)
	mundo.reset_player(ArenaFinalTeste.ponto(370, 118))
	mundo.player().corpo.spdv = 2.0
	await comandos.frames(12)
	verifica.check(is_instance_valid(_rei) and _rei.hp == 9 and Game.partida.boss_hp == 9 and Game.partida.player_lives == Game.partida.max_lives,
		"pisao com ele atordoado tira 1")
	verifica.check(is_instance_valid(_rei) and _rei.vida.nivel_dano() == 1, "1o golpe ja aparece no gaviao (linha de dano 1)")
	await comandos.frames(45)
	mundo.reset_player(ArenaFinalTeste.ponto(370, 118))
	mundo.player().corpo.spdv = 2.0
	await comandos.frames(12)
	verifica.check(is_instance_valid(_rei) and _rei.hp == 8 and _rei.corpo.state == "subida", "2o golpe: ele levanta voo")
	# piscando depois do golpe ele nao machuca: subir logo depois do pisao nao fere o pato
	await comandos.frames(20)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "2o golpe: o gaviao subindo nao machuca o pato")


func _caixa_no_atordoado() -> void:
	# caixa arremessada: no atordoado ela so quica (a caixa atordoa, nao tira vida)
	_rei.position = ArenaFinalTeste.ponto(400, 152)
	_rei.ciclo.force_state("atordoado", 999)
	_rei._hurt_until = -1
	var hp_antes: int = _rei.hp
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	caixa.position = ArenaFinalTeste.ponto(344, 160)
	caixa.corpo.vel = Vector2.ZERO
	caixa.corpo.state = "idle"
	mundo.reset_player(ArenaFinalTeste.ponto(328, 160))
	mundo.player().corpo.xscale = 1
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	for i in 60:
		await comandos.frames(1)
		if caixa.corpo.state == "idle":
			break
	verifica.check(_rei.hp == hp_antes and Game.partida.boss_hp == hp_antes and _rei.corpo.state == "atordoado" and caixa.corpo.state == "idle",
		"caixa no Rei atordoado nao tira vida: so quica e cai (hp %d, %s, caixa %s)" % [_rei.hp, _rei.corpo.state, caixa.corpo.state])
	verifica.check(_rei.vida.nivel_dano() == 1, "o desenho do dano so muda com o pisao (linha %d)" % _rei.vida.nivel_dano())
	await _caixa_atordoa.rodar(_rei, caixa)


func _atordoado_aceita_golpe() -> void:
	# atordoado aceita 2 golpes mesmo depois de um golpe no ataque anterior
	_rei.hp = 8
	Game.partida.boss_hp = 8
	_rei.corpo.golpe_no_ataque = true
	_rei._hurt_until = -1
	_rei.position = ArenaFinalTeste.ponto(400, 152)
	_rei.ciclo.force_state("atordoado", 999)
	_rei.corpo.golpe_no_ataque = true
	verifica.check(_rei.vida.pode_levar_golpe(), "atordoado ele pode ser pisado mesmo com o golpe do ataque anterior")
	_rei.hit(1)
	_rei._hurt_until = -1
	verifica.check(_rei.hp == 7, "o golpe no atordoado conta (hp %d)" % _rei.hp)
