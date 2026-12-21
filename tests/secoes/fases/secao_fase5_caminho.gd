class_name SecaoFase5Caminho
extends RefCounted
## Fase 6 do jogo (id fase5), refeita em 2026-12-21: o caminho ate o duelo. A adega dos barris (aviso antes
## de rolar; encostar tira 1 coracao empurrando e derrubando, decisao do dono), a parede fragil que so o
## barril quebra, a fonte do claustro que so se atravessa mergulhando e a garoa so a ceu aberto.

const T := 16.0
const F := 21
const ADEGA_ALTO_Y := (F - 2) * T
const ADEGA_MEIO_Y := (F + 2) * T
const PRATELEIRA_Y := (F - 5) * T
const AGUA_Y := (F + 1) * T
const PEDESTAL := Vector2(226 * T, 232 * T)
const CLAUSTRO := Vector2(200 * T, 300 * T)
const AVISO_MINIMO := 40  # quadros entre o aviso e o barril sair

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
	_trechos()
	mundo.parar_inimigos()
	await _barril_avisa_antes()
	await _barril_desce_a_escada()
	await _barril_derruba_o_pato()
	await _barril_quebra_a_parede()
	await _fonte_pede_mergulho()
	_garoa_so_no_claustro()


func _trechos() -> void:
	print("-- fase 6: o caminho longo ate o trono")
	verifica.check(Game.sala.room_width == 6400, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 6, "seis checkpoints")
	var vidas := arvore.current_scene.find_children("Vida*", "", true, false)
	verifica.check(vidas.size() == 2, "duas vidas (%d)" % vidas.size())
	var gavioes := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("gaviaozinho.tscn"))
	var aguias := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(gavioes.size() == 5 and aguias.is_empty(), "poucos inimigos: cinco gavioezinhos e nenhuma aguia (%d)" % gavioes.size())
	verifica.check(mundo.node("Entidades/ReiPassagem") != null, "o Rei passa pelo claustro antes do duelo")


func _barris() -> Array:
	return mundo.node("Mecanicas").get_children().filter(func(n: Node) -> bool: return n is BarrilRolando)


func _limpa_barris() -> void:
	for barril: Node in _barris():
		barril.queue_free()


func _barril_avisa_antes() -> void:
	print("-- fase 6: o aviso toca antes do barril rolar")
	var lancador: LancadorBarris = mundo.node("Mecanicas/Lancador1")
	Game.partida.debug_invincible = true
	mundo.reset_player(Vector2(170 * T, ADEGA_ALTO_Y))
	var primeiro_aviso := -1
	var saiu := -1
	for i in lancador.intervalo + 60:
		await comandos.frames(1)
		if primeiro_aviso < 0 and lancador.avisando():
			primeiro_aviso = i
		if saiu < 0 and _barris().any(func(b: Node2D) -> bool: return b.position.x > lancador.position.x - 40.0):
			saiu = i
			break
	Game.partida.debug_invincible = false
	verifica.check(primeiro_aviso >= 0 and saiu - primeiro_aviso >= AVISO_MINIMO,
		"o aviso vem %d quadros antes do barril (minimo %d)" % [saiu - primeiro_aviso, AVISO_MINIMO])
	_limpa_barris()


func _rola(x: float, y: float, sentido: int) -> BarrilRolando:
	var barril: BarrilRolando = load("res://scenes/barril_rolando.tscn").instantiate()
	barril.sentido = sentido
	barril.position = Vector2(x, y)
	mundo.node("Mecanicas").add_child(barril)
	return barril


func _barril_desce_a_escada() -> void:
	print("-- fase 6: o barril desce a escada da adega")
	mundo.reset_player(Vector2(100 * T, F * T))
	var barril := _rola(162 * T, ADEGA_ALTO_Y, -1)
	var chegou := false
	for i in 200:
		await comandos.frames(1)
		chegou = chegou or (is_instance_valid(barril) and barril.position.y == ADEGA_MEIO_Y)
	verifica.check(chegou, "do andar alto ele rola escada abaixo ate o do meio")
	_limpa_barris()


func _barril_derruba_o_pato() -> void:
	print("-- fase 6: o barril tira 1 coracao, empurrando e derrubando")
	Game.partida.player_lives = Game.partida.max_lives
	var p := mundo.player()
	mundo.reset_player(Vector2(146 * T, ADEGA_MEIO_Y))
	await comandos.frames(2)
	var x0 := p.position.x
	_rola(x0 + 40.0, ADEGA_MEIO_Y, -1)
	var derrubado := false
	var menor_x := x0
	for i in 60:
		await comandos.frames(1)
		derrubado = derrubado or p.corpo.player_state == "hurt"
		menor_x = minf(menor_x, p.position.x)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "perde um coracao (%d)" % Game.partida.player_lives)
	verifica.check(derrubado and menor_x < x0 - 4.0, "e e derrubado para longe do barril (x %.0f -> %.0f)" % [x0, menor_x])
	_limpa_barris()
	await comandos.frames(120)
	Game.partida.player_lives = Game.partida.max_lives


func _barril_quebra_a_parede() -> void:
	print("-- fase 6: so o barril quebra a parede fragil da prateleira")
	var parede: ParedeFragil = mundo.node("Mecanicas/ParedeFragil")
	var pena: Node2D = mundo.node("Itens/PenaDourada")
	verifica.check(not parede.quebrada and parede.is_in_group("solid"), "a parede comeca inteira e solida")
	Game.partida.debug_invincible = true
	mundo.reset_player(Vector2(175 * T, PRATELEIRA_Y))
	Input.action_press("left")
	await comandos.frames(40)
	Input.action_release("left")
	verifica.check(not parede.quebrada, "o pato encostado nao quebra a parede")
	mundo.reset_player(Vector2(178 * T + 8.0, ADEGA_ALTO_Y))
	_rola(170 * T, PRATELEIRA_Y, -1)
	for i in 160:
		await comandos.frames(1)
		if parede.quebrada:
			break
	verifica.check(parede.quebrada and not parede.is_in_group("solid"), "o barril bate e ela desmorona")
	Game.progresso.penas.erase("fase5")
	mundo.reset_player(pena.position)
	await comandos.frames(6)
	verifica.check(Game.progresso.tem_pena("fase5"), "atras dela estava a pena dourada")
	Game.partida.debug_invincible = false
	Game.legendas.pular_todas()
	_limpa_barris()


func _fonte_pede_mergulho() -> void:
	print("-- fase 6: a fonte do claustro so se atravessa por baixo")
	var p := mundo.player()
	mundo.reset_player(Vector2(PEDESTAL.x - 40.0, AGUA_Y - 24.0))
	await comandos.frames(60)
	Input.action_press("right")
	await comandos.frames(90)
	Input.action_release("right")
	verifica.check(p.corpo.swim != "none" and p.position.x < PEDESTAL.x, "nadando por cima, o pedestal da fonte barra (x=%.0f)" % p.position.x)
	Input.action_press("down")
	Input.action_press("right")
	for i in 300:
		await comandos.frames(1)
		if p.position.x > PEDESTAL.y + 8.0:
			break
	Input.action_release("down")
	Input.action_release("right")
	verifica.check(p.position.x > PEDESTAL.y, "mergulhando passa por baixo dele (x=%.0f)" % p.position.x)
	await comandos.frames(90)


func _garoa_so_no_claustro() -> void:
	var fundo: FundoFase = mundo.node("Fundo")
	var clima := (mundo.node("Ambiente") as Ambiente).clima
	verifica.check(fundo.trecho_aberto() == CLAUSTRO and clima.tipo == "chuva",
		"garoa fina, so no claustro a ceu aberto (%s, %s)" % [fundo.trecho_aberto(), clima.tipo])
