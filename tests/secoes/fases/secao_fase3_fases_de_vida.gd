class_name SecaoFase3FasesDeVida
extends RefCounted
## Fase 4 do jogo (id fase3): as 3 fases de vida do jacare gigante (pedido 2026-12-13, 5 golpes
## em 3 fases). Fase 1 saltos e mordida; fase 2 a rabada com a onda; fase 3 o mergulho fundo e a
## investida pela superficie, que bate num tronco e deixa o jacare tonto (a abertura).

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _jacare: Node2D


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar(jacare: Node2D) -> void:
	_jacare = jacare
	_fases_pela_vida()
	await _rabada_solta_onda()
	await _investida_bate_no_tronco()
	_volta_inteiro()


func _fases_pela_vida() -> void:
	print("-- jacare: 3 fases de vida")
	var fases := []
	for hp in [5, 4, 3, 2, 1]:
		_jacare.hp = hp
		fases.append(_jacare.corpo.fase_de_vida())
	verifica.check(fases == [1, 1, 2, 2, 3], "5 golpes em 3 fases de vida (%s)" % [fases])
	_jacare.hp = 3
	_jacare.corpo.leaps_left = 0
	_jacare.ciclo._rabada_feita = false
	_jacare.ciclo._atacar()
	verifica.check(_jacare.corpo.state == "rabada", "fase 2: sem saltos, vem a rabada (%s)" % _jacare.corpo.state)
	_jacare.ciclo._atacar()
	verifica.check(_jacare.corpo.state == "mordida_aviso", "fase 2: depois da rabada, a mordida (%s)" % _jacare.corpo.state)
	_jacare.hp = 1
	_jacare.corpo.leaps_left = 0
	_jacare.ciclo._atacar()
	verifica.check(_jacare.corpo.state == "mergulho", "fase 3: sem saltos, o mergulho fundo (%s)" % _jacare.corpo.state)


## A onda da rabada corre pela superficie e derruba quem esta em pe num tronco no caminho.
func _rabada_solta_onda() -> void:
	print("-- fase 2: rabada e onda")
	_jacare.hp = 3
	var tronco: TroncoBoiando = mundo.node("Mecanicas/TroncoArena4")
	mundo.reset_player(Vector2(tronco.get_rect().get_center().x, 298))
	await comandos.frames(20)
	var vidas := Game.partida.player_lives
	_jacare.position = Vector2(SecaoFase3.X0 + 960.0, _jacare.corpo.surface())
	_jacare.ciclo.force_state("rabada")
	var onda_saiu := false
	var x_onda0 := 0.0
	for i in 160:
		await comandos.frames(1)
		if _jacare.rabada.onda_ativa and not onda_saiu:
			onda_saiu = true
			x_onda0 = _jacare.rabada.onda_x
		if Game.partida.player_lives < vidas:
			break
	verifica.check(onda_saiu and _jacare.rabada.onda_dir == 1 and _jacare.corpo.dir == -1,
		"a cauda aponta para o pato e a onda corre para ele (x %.0f)" % x_onda0)
	verifica.check(Game.partida.player_lives == vidas - 1, "a onda derruba quem fica em pe no tronco")
	verifica.check(not _jacare.vida.pode_levar_golpe(), "a rabada nao e abertura para o pisao")
	_jacare.rabada.apagar_onda()
	await comandos.frames(90)  # (pisca do dano)


## Investida pela superficie: o pato em pe num tronco fica por cima, o jacare bate no tronco e
## fica tonto; o pisao nele conta.
func _investida_bate_no_tronco() -> void:
	print("-- fase 3: mergulho, investida e tonto no tronco")
	_jacare.hp = 1
	Game.partida.boss_hp = 1
	_jacare._hurt_until = -1
	var tronco: TroncoBoiando = mundo.node("Mecanicas/TroncoArena3")
	mundo.reset_player(Vector2(tronco.get_rect().get_center().x, 298))
	await comandos.frames(20)
	var vidas := Game.partida.player_lives
	_jacare.ciclo.force_state("mergulho", 20)
	var visto := {}
	for i in 400:
		await comandos.frames(1)
		visto[_jacare.corpo.state] = true
		if _jacare.corpo.state == "tonto":
			break
	verifica.check(visto.has("mergulho") and visto.has("investida") and _jacare.corpo.state == "tonto",
		"mergulha, dispara pela superficie e bate num tronco (%s)" % [visto.keys()])
	verifica.check(Game.partida.player_lives == vidas and _jacare.mordida.tronco != null
		and _jacare.mordida.tronco.esta_mordido(), "o pato no tronco fica por cima; o tronco batido treme")
	verifica.check(_jacare.vida.pode_levar_golpe() and not _jacare.harmful(), "tonto: a abertura do pisao")
	_jacare.ciclo.force_state("investida", 999)
	_jacare.corpo.dir = -1
	_jacare.position = Vector2(SecaoFase3.X0 + 1201.0, _jacare.corpo.surface())  # (focinho no vao entre os troncos 4 e 5)
	await comandos.frames(1)
	verifica.check(not _jacare.vida.pode_levar_golpe() and _jacare.harmful(), "disparando: machuca e nao da para pisar")


func _volta_inteiro() -> void:
	_jacare.mordida.solta_tronco()
	_jacare.hp = 5
	Game.partida.boss_hp = 5
	_jacare._hurt_until = -1
	_jacare.corpo.state = "espera"
