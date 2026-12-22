class_name SecaoFase7Vento
extends RefCounted
## Os mecanismos do Vento Forte (fase 8): venezianas com alavanca, respiros, vendaval com ameias,
## queda no telhado, cestos do cabo e os tubos da chamine.

const FOLGA := 1.0

var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	await _alavanca_troca_o_vento()
	await _respiros()
	await _ameia_abriga()
	await _queda_no_telhado()
	await _cesto_so_anda_no_vento()
	await _troca_de_cesto()
	await _chamine()


func _alavanca_troca_o_vento() -> void:
	print("-- a alavanca escolhe onde o vento sopra")
	var contra: Veneziana = mundo.node("Mecanicas/JanelaContra")
	var favor: Veneziana = mundo.node("Mecanicas/JanelaFavor")
	verifica.check(contra.aberta and not favor.aberta and not (mundo.node("Mecanicas/VentoFavor") as AreaVento).is_blowing(),
		"no comeco sopra contra o pato no 1o andar e nada no 2o")
	verifica.check(not await _salta(Vector2(590, 2848), KEY_LEFT, 520.0), "com o vento na cara o fosso nao se passa")
	verifica.check(not await _salta(Vector2(330, 2704), KEY_RIGHT, 396.0), "sem vento nas costas o fosso largo nao se passa")
	mundo.reset_player(Vector2(904, 2848))
	await comandos.frames(5)
	verifica.check(not contra.aberta and favor.aberta, "encostar na alavanca fecha uma janela e abre a outra")
	verifica.check(await _salta(Vector2(590, 2848), KEY_LEFT, 520.0), "sem o vento contra o pato atravessa")
	verifica.check(await _salta(Vector2(330, 2704), KEY_RIGHT, 396.0), "com o vento nas costas o pulo alcanca o outro lado")


## Corre de 'inicio' ate a beirada, pula duas vezes e diz se pousou na mesma altura do outro lado.
func _salta(inicio: Vector2, tecla: Key, beirada: float) -> bool:
	var p := mundo.player()
	var sentido := 1.0 if tecla == KEY_RIGHT else -1.0
	mundo.reset_player(inicio)
	comandos.key_event(tecla, true)
	for i in 90:
		await comandos.frames(1)
		if (p.position.x - beirada) * sentido >= 0.0:
			break
	await comandos.play(50, [], {0: KEY_SPACE, 20: KEY_SPACE})
	for i in 60:
		if p.colisao.no_chao():
			break
		await comandos.frames(1)
	comandos.key_event(tecla, false)
	await comandos.frames(3)
	return absf(p.position.y - inicio.y) < FOLGA and (p.position.x - beirada) * sentido > 60.0


func _respiros() -> void:
	print("-- os dois respiros dividem o mesmo vento")
	var p := mundo.player()
	var subida: Veneziana = mundo.node("Mecanicas/JanelaSubida")
	var saida: Veneziana = mundo.node("Mecanicas/JanelaSaida")
	verifica.check(not subida.aberta and saida.aberta, "no comeco so o respiro da saida sopra")
	mundo.reset_player(Vector2(736, 2544))
	await comandos.frames(5)
	verifica.check(subida.aberta and not saida.aberta, "a primeira alavanca manda o vento para o da prateleira")
	mundo.reset_player(Vector2(656, 2560))
	await comandos.frames(90)
	verifica.check(p.position.y < 2480.0, "e ele levanta o pato acima da prateleira (y=%.0f)" % p.position.y)
	mundo.reset_player(Vector2(96, 2544))
	await comandos.frames(5)
	verifica.check(not subida.aberta and saida.aberta, "a segunda, do outro lado do fosso, devolve o vento a saida")
	mundo.reset_player(Vector2(192, 2560))
	await comandos.frames(110)
	verifica.check(p.position.y < 2416.0, "que leva ao andar de cima (y=%.0f)" % p.position.y)


func _ameia_abriga() -> void:
	print("-- o vendaval da muralha e as ameias")
	var p := mundo.player()
	mundo.set_gust("Mecanicas/Vendaval1", true)
	mundo.reset_player(Vector2(472, 2160))
	await comandos.frames(60)
	verifica.check(absf(p.position.x - 472.0) < FOLGA, "atras da ameia o vendaval nao chega (x=%.0f)" % p.position.x)
	mundo.set_gust("Mecanicas/Vendaval1", true)
	mundo.reset_player(Vector2(520, 2160))
	await comandos.hold(KEY_LEFT, 50)
	verifica.check(p.position.x > 525.0, "fora dela, nem andando ele avanca (x=%.0f)" % p.position.x)
	mundo.set_gust("Mecanicas/Vendaval1", false)
	mundo.reset_player(Vector2(560, 2160))
	await comandos.hold(KEY_LEFT, 30)
	verifica.check(p.position.x < 505.0, "na calmaria ele corre ate a proxima (x=%.0f)" % p.position.x)


func _queda_no_telhado() -> void:
	print("-- quem cai volta pelo telhado")
	var p := mundo.player()
	mundo.set_gust("Mecanicas/Vendaval1", false)
	mundo.reset_player(Vector2(400, 2140))
	await comandos.frames(80)
	verifica.check(p.position.y == 2272.0 and Game.partida.player_lives == Game.partida.max_lives - 1,
		"cai no telhado e perde 1 coracao (y=%.0f, vidas %d)" % [p.position.y, Game.partida.player_lives])
	mundo.reset_player(Vector2(756, 2272))
	await comandos.hold(KEY_LEFT, 75)
	verifica.check(p.position.y == 2160.0, "a escada curta leva de volta ao passeio (y=%.0f)" % p.position.y)


func _cesto_so_anda_no_vento() -> void:
	print("-- os cestos do cabo")
	var p := mundo.player()
	var cesto: CestoVento = mundo.node("Mecanicas/Cesto1")
	var de_volta: CestoVento = mundo.node("Mecanicas/Cesto2")
	await _espera(func(): return cesto.sopro() == 0 and cesto.position.x == cesto._descanso.x, 600)
	var parado := cesto.position.x
	await comandos.frames(5)
	verifica.check(cesto.position.x == parado, "na calmaria o cesto fica parado")
	mundo.reset_player(cesto.position)
	await _espera(func(): return cesto.sopro() != 0, 120)
	await comandos.frames(100)
	verifica.check(cesto.position.x >= parado + 90.0 and absf(p.position.x - cesto.position.x) < 2.0 and p.position.y == cesto.position.y,
		"na rajada ele anda e leva o pato, que nao e empurrado para fora (cesto %.0f, pato %.0f)" % [cesto.position.x, p.position.x])
	verifica.check(de_volta.position.x < de_volta._descanso.x, "o do cabo de volta vem ao encontro dele")


func _troca_de_cesto() -> void:
	var ida: CestoVento = mundo.node("Mecanicas/Cesto1")
	var volta: CestoVento = mundo.node("Mecanicas/Cesto2")
	await _espera(func(): return ida.sopro() == 0, 200)
	var folga := volta.get_rect().position.x - ida.get_rect().end.x
	verifica.check(folga > 30.0 and folga < 64.0, "no meio do vao eles param a um pulo um do outro (%.0f px)" % folga)
	var tres: Array[CestoVento] = []
	for i in [3, 4, 5]:
		tres.append(mundo.node("Mecanicas/Cesto%d" % i))
	verifica.check(tres[0].cabo_de_volta != tres[1].cabo_de_volta and tres[1].cabo_de_volta != tres[2].cabo_de_volta,
		"no segundo vao sao tres cestos, em cabos alternados")


func _chamine() -> void:
	print("-- os tubos da chamine")
	var p := mundo.player()
	var primeiro: AreaVento = mundo.node("Mecanicas/Tubo1")
	var segundo: AreaVento = mundo.node("Mecanicas/Tubo2")
	var juntos := 0
	for i in 280:
		await comandos.frames(1)
		if primeiro.is_blowing() == segundo.is_blowing():
			juntos += 1
	verifica.check(juntos == 0, "quando um tubo liga o outro desliga (%d quadros juntos)" % juntos)
	mundo.set_gust("Mecanicas/Tubo1", true)
	mundo.reset_player(Vector2(336, 1152))
	await comandos.frames(90)
	verifica.check(p.position.y < 992.0, "o tubo ligado leva ao patamar seguinte (y=%.0f)" % p.position.y)
	mundo.reset_player(Vector2(448, 992))
	await comandos.frames(60)
	verifica.check(p.position.y > 992.0, "a pedra solta do patamar cai com o pato parado nela")


func _espera(pronto: Callable, limite: int) -> void:
	for i in limite:
		if pronto.call():
			return
		await comandos.frames(1)
	verifica.check(false, "tempo esgotado esperando o vento (%d quadros)" % limite)
