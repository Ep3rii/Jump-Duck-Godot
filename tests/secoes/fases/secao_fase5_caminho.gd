class_name SecaoFase5Caminho
extends RefCounted
## Fase 6 do jogo (id fase5), refeita em 2026-12-21: o caminho ate o duelo. A adega dos barris (aviso antes
## de rolar; encostar tira 1 coracao empurrando e derrubando, decisao do dono), a parede fragil que so o
## barril quebra, a fonte do claustro que so se atravessa mergulhando, os tanques com registro e a garoa so a ceu aberto.

const T := 16.0
const NOBRE_Y := 16 * T  # galeria, boca da adega, claustro e sala
const MEIO_Y := 24 * T
const BAIXO_Y := 32 * T
const FUNDO_DO_TANQUE_Y := 25 * T
const LINHA_DA_AGUA_Y := 17 * T
const PEDESTAL := Vector2(246 * T, 252 * T)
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
	await _barril_vira_e_desce()
	await _barril_derruba_o_pato()
	await _barril_quebra_o_muro()
	await _pena_atras_do_muro()
	await _registro_enche_e_esvazia()
	await _fonte_pede_mergulho()
	await _fonte_vazia_abre_o_tunel()
	await _chave_da_antessala()
	_garoa_so_no_claustro()


func _trechos() -> void:
	print("-- fase 6: o caminho longo ate o trono")
	verifica.check(Game.sala.room_width == 6400, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 8, "oito checkpoints")
	var vidas := arvore.current_scene.find_children("Vida*", "", true, false)
	verifica.check(vidas.size() == 3, "tres vidas (%d)" % vidas.size())
	var gavioes := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("gaviaozinho.tscn"))
	var aguias := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(gavioes.size() == 7 and aguias.is_empty(), "poucos inimigos: sete gavioezinhos e nenhuma aguia (%d)" % gavioes.size())
	verifica.check(mundo.node("Entidades/ReiPassagem") != null, "o Rei passa pelo claustro antes do duelo")


func _barris() -> Array:
	return mundo.node("Mecanicas").get_children().filter(func(n: Node) -> bool: return n is BarrilRolando)


func _limpa_barris() -> void:
	for barril: Node in _barris():
		barril.queue_free()


func _barril_avisa_antes() -> void:
	print("-- fase 6: o aviso toca antes do barril rolar")
	var lancador: LancadorBarris = mundo.node("Mecanicas/LancadorSubida")
	Game.partida.debug_invincible = true
	mundo.reset_player(Vector2(170 * T, MEIO_Y))
	var primeiro_aviso := -1
	var saiu := -1
	for i in lancador.intervalo + 60:
		await comandos.frames(1)
		if primeiro_aviso < 0 and lancador.avisando():
			primeiro_aviso = i
		if saiu < 0 and _barris().any(func(b: Node2D) -> bool: return b.position.distance_to(lancador.position) < 40.0):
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


## Os andares da adega sao em ziguezague: o barril cai pelo vao, vira na parede e segue pelo de baixo.
func _barril_vira_e_desce() -> void:
	print("-- fase 6: o barril vira na parede e segue de andar em andar")
	mundo.reset_player(Vector2(100 * T, NOBRE_Y))
	var barril := _rola(180 * T, NOBRE_Y, 1)
	barril.viradas = 1
	var no_do_meio := false
	var virou := false
	for i in 260:
		await comandos.frames(1)
		if not is_instance_valid(barril):
			break
		no_do_meio = no_do_meio or barril.position.y == MEIO_Y
		virou = virou or barril.sentido == -1
	verifica.check(no_do_meio and virou, "cai do andar alto, bate na parede e volta rolando")
	_limpa_barris()


func _barril_derruba_o_pato() -> void:
	print("-- fase 6: o barril tira 1 coracao, empurrando e derrubando")
	Game.partida.player_lives = Game.partida.max_lives
	var p := mundo.player()
	mundo.reset_player(Vector2(168 * T, MEIO_Y))
	await comandos.frames(2)
	var x0 := p.position.x
	_rola(x0 + 40.0, MEIO_Y, -1)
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


func _barril_quebra_o_muro() -> void:
	print("-- fase 6: so um barril abre o muro do poco")
	var muro: ParedeFragil = mundo.node("Mecanicas/MuroPoco")
	Game.partida.debug_invincible = true
	mundo.reset_player(Vector2(126 * T, NOBRE_Y))
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(not muro.quebrada and mundo.player().position.x < muro.position.x, "o pato encostado nao passa nem quebra")
	_rola(120 * T, NOBRE_Y, 1).viradas = 2
	for i in 160:
		await comandos.frames(1)
		if muro.quebrada:
			break
	verifica.check(muro.quebrada and not muro.is_in_group("solid"), "o barril bate e ele desmorona, sem virar de lado")
	_limpa_barris()


func _pena_atras_do_muro() -> void:
	var muro: ParedeFragil = mundo.node("Mecanicas/MuroPena")
	var pena: Node2D = mundo.node("Itens/PenaDourada")
	mundo.reset_player(Vector2(180 * T, MEIO_Y))
	await comandos.frames(420)
	verifica.check(not muro.quebrada, "com o pato em outro andar o muro da pena continua de pe")
	verifica.check(pena.position.x < muro.position.x, "a pena fica atras dele")
	mundo.reset_player(Vector2(182 * T, NOBRE_Y))
	for i in 420:
		await comandos.frames(1)
		if muro.quebrada:
			break
	verifica.check(muro.quebrada, "com o pato ali, um barril o derruba")
	Game.progresso.penas.erase("fase5")
	mundo.reset_player(pena.position)
	await comandos.frames(6)
	verifica.check(Game.progresso.tem_pena("fase5"), "e a pena dourada e dele")
	Game.legendas.pular_todas()
	_limpa_barris()


func _espera_tanque(tanque: TanqueAgua) -> void:
	for i in 300:
		await comandos.frames(1)
		if tanque.parado():
			return


## Decisao do dono (2026-12-21): o nivel novo fica; girar de novo desfaz.
func _registro_enche_e_esvazia() -> void:
	print("-- fase 6: o registro enche o tanque e o nivel fica")
	var tanque: TanqueAgua = mundo.node("Agua/TanqueEntrada")
	var registro: AcionadorToque = mundo.node("Mecanicas/RegistroEntrada")
	var p := mundo.player()
	verifica.check(tanque.tiles_h == 0 and not tanque.visible, "comeca vazio")
	mundo.reset_player(registro.position)
	await comandos.frames(3)
	verifica.check(registro.girado, "encostou, girou")
	await _espera_tanque(tanque)
	await comandos.frames(60)
	verifica.check(tanque.surface_y() == LINHA_DA_AGUA_Y and p.corpo.swim == "surface" and p.position.y < LINHA_DA_AGUA_Y + 10.0,
		"a agua sobe e leva o pato ate perto da borda (y=%.0f)" % p.position.y)
	await comandos.frames(240)
	verifica.check(tanque.surface_y() == LINHA_DA_AGUA_Y, "e fica cheio")
	mundo.reset_player(registro.position + Vector2(-48.0, 0.0))
	await comandos.frames(3)
	mundo.reset_player(registro.position)
	await comandos.frames(3)
	verifica.check(not registro.girado, "girando de novo, desfaz")
	await _espera_tanque(tanque)
	await comandos.frames(60)
	verifica.check(tanque.tiles_h == 0 and not registro.girado, "o tanque esvazia, e descer com a agua em cima do registro nao o gira")


func _fonte_pede_mergulho() -> void:
	print("-- fase 6: a fonte do claustro so se atravessa por baixo")
	var p := mundo.player()
	mundo.reset_player(Vector2(PEDESTAL.x - 40.0, LINHA_DA_AGUA_Y - 24.0))
	await comandos.frames(60)
	await comandos.hold(KEY_RIGHT, 90)
	verifica.check(p.corpo.swim != "none" and p.position.x < PEDESTAL.x, "nadando por cima, o pedestal barra (x=%.0f)" % p.position.x)
	var folego := 1.0
	Input.action_press("down")
	Input.action_press("right")
	for i in 300:
		await comandos.frames(1)
		folego = minf(folego, Game.partida.air_ratio)
		if p.position.x > PEDESTAL.y + 8.0:
			break
	Input.action_release("down")
	Input.action_release("right")
	verifica.check(p.position.x > PEDESTAL.y and folego > 1.0 / 3.0, "mergulhando passa, com folego de sobra (%.0f%%)" % (folego * 100.0))
	await comandos.frames(90)


func _fonte_vazia_abre_o_tunel() -> void:
	print("-- fase 6: esvaziar a fonte abre o tunel do fundo")
	var tanque: TanqueAgua = mundo.node("Agua/TanqueFonte")
	var comporta: Node2D = mundo.node("Mecanicas/ComportaTunel")
	var p := mundo.player()
	verifica.check(not comporta.is_open, "cheia, o tunel fica fechado")
	mundo.reset_player((mundo.node("Mecanicas/RegistroFonte") as Node2D).position)
	await comandos.frames(3)
	await _espera_tanque(tanque)
	verifica.check(tanque.tiles_h == 0 and comporta.is_open, "vazia, a comporta sobe")
	mundo.reset_player(Vector2(258 * T, FUNDO_DO_TANQUE_Y))
	await comandos.hold(KEY_RIGHT, 170)
	verifica.check(p.position.x > 271 * T and p.position.y == FUNDO_DO_TANQUE_Y, "o pato anda pelo tunel ate o outro tanque (%s)" % p.position)


func _chave_da_antessala() -> void:
	print("-- fase 6: a chave da antessala abre a porta da arena")
	var porta: Node2D = mundo.node("Mecanicas/PortaAntessala")
	Game.partida.keys = 0
	mundo.reset_player((mundo.node("Itens/Chave1") as Node2D).position)
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1 and porta.trancada, "a chave fica na galeria de retratos")
	mundo.reset_player(Vector2(porta.position.x - 24.0, NOBRE_Y))
	await comandos.hold(KEY_RIGHT, 30)
	await comandos.frames(30)
	verifica.check(porta.is_open, "e abre a porta")
	Game.partida.debug_invincible = false


func _garoa_so_no_claustro() -> void:
	var fundo: FundoFase = mundo.node("Fundo")
	var clima := (mundo.node("Ambiente") as Ambiente).clima
	verifica.check(fundo.trecho_aberto() == CLAUSTRO and clima.tipo == "chuva",
		"garoa fina, so no claustro a ceu aberto (%s, %s)" % [fundo.trecho_aberto(), clima.tipo])
