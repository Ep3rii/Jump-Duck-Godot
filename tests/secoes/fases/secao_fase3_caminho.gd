class_name SecaoFase3Caminho
extends RefCounted
## Fase 4 do jogo (id fase3): o caminho ate a arena (2026-12-21): a sombra que so aparece, a caixa da torre
## partida, a emboscada da travessia (1 coracao, 1 s de aviso, ilhas seguras) e o covil sem chuva.

const AGUA_Y := 304.0
const NO_TRONCO_Y := 298.0
const TORRE_Y := 48.0
const BOIANDO_Y := 310.0
const DECK_DE_CIMA_Y := 112.0
const DECK_DE_BAIXO_Y := 240.0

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
	_territorio()
	await _sombra_nao_machuca()
	await _juncos_escondem()
	await _a_cacada_morde_no_aberto()
	await _elevador_do_aqueduto()
	await _caixa_na_torre_partida()
	await _emboscada_avisa_e_morde()
	await _emboscada_erra_quem_sai()
	await _ilha_segura()
	await _bocada_derruba_a_estacada()
	await _covil_sem_chuva()
	await _jacare_dormindo_acorda()


func _territorio() -> void:
	print("-- fase 4: territorio do jacare")
	verifica.check(Game.sala.room_width == 9280, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("dica").is_empty(), "sem placa: os rastros contam a historia")
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 8, "oito checkpoints")
	var clima := (mundo.node("Ambiente") as Ambiente).clima
	verifica.check(clima.chove() and clima.particulas.size() > ClimaAmbiente.GOTAS * 2, "chuva mais forte que a do brejo (%d gotas)" % clima.particulas.size())


func _sombra_nao_machuca() -> void:
	print("-- fase 4: a sombra passa por baixo do pato")
	var sombra: SombraJacare = mundo.node("Mecanicas/SombraQuePassa")
	verifica.check(not sombra.visible, "a sombra espera o pato chegar")
	var vidas := Game.partida.player_lives
	mundo.reset_player(Vector2(1290, 290))
	await comandos.frames(150)
	verifica.check(sombra.position.x < 1290.0, "ela atravessou o lago (x=%.0f)" % sombra.position.x)
	verifica.check(Game.partida.player_lives == vidas, "sem machucar")
	mundo.reset_player(Vector2(1010, AGUA_Y))
	await comandos.frames(60)
	verifica.check(not sombra.passando(), "e nao volta")


## Meio da moita, boiando.
func _na_moita(nome: String) -> Vector2:
	return (mundo.node("Mecanicas/" + nome) as MoitaJuncos).get_rect().get_center() * Vector2(1, 0) + Vector2(0, BOIANDO_Y)


func _juncos_escondem() -> void:
	print("-- fase 4: nos juncos a sombra nao ve o pato")
	var cacada: CacadaJacare = mundo.node("Mecanicas/Cacada1")
	Game.partida.player_lives = Game.partida.max_lives
	mundo.reset_player(_na_moita("Moita2"))
	var viu := false
	var passou_por_baixo := false
	for i in 900:
		await comandos.frames(1)
		viu = viu or cacada.estado != "ronda"
		passou_por_baixo = passou_por_baixo or absf(cacada.sombra_em() - mundo.player().position.x) < 16.0
	verifica.check(passou_por_baixo and not viu, "ela passa por baixo da moita e segue")
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "sem morder")


## Decisao do dono (2026-12-21): fora dos juncos ela morde, com o aviso de 1 s da travessia.
func _a_cacada_morde_no_aberto() -> void:
	print("-- fase 4: no aberto a sombra avisa e morde")
	var cacada: CacadaJacare = mundo.node("Mecanicas/Cacada1")
	Game.partida.player_lives = Game.partida.max_lives
	mundo.reset_player(Vector2(111 * 16.0, BOIANDO_Y))
	var aviso := 0
	for i in 900:
		await comandos.frames(1)
		aviso += int(cacada.estado == "aviso")
		if cacada.estado == "bote":
			break
	verifica.check(aviso >= 55, "um segundo de bolhas antes (%d quadros)" % aviso)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "e a mordida tira 1 coracao")
	Game.partida.player_lives = Game.partida.max_lives
	await comandos.frames(240)
	mundo.reset_player(Vector2(111 * 16.0, BOIANDO_Y))
	await _espera_estado(cacada, "aviso")
	mundo.reset_player(_na_moita("Moita2"))
	await comandos.frames(80)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "quem chega aos juncos a tempo escapa")


func _elevador_do_aqueduto() -> void:
	print("-- fase 4: o elevador leva a caixa do nivel de baixo ao de cima")
	var elevador: Node2D = mundo.node("Mecanicas/Elevador")
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	verifica.check(caixa.position.y == DECK_DE_BAIXO_Y, "a caixa comeca no nivel de baixo")
	mundo.reset_player(Vector2(245 * 16.0, DECK_DE_CIMA_Y))
	for i in 900:
		await comandos.frames(1)
		if elevador._t == 0.0:
			break
	caixa.position = elevador.position + Vector2(24.0, -16.0)
	var chegou := false
	for i in 600:
		await comandos.frames(1)
		chegou = chegou or caixa.position.y == DECK_DE_CIMA_Y
	verifica.check(chegou, "e sobe com ele ate o tabuleiro alto")
	caixa.reset_to_start()


func _caixa_na_torre_partida() -> void:
	print("-- fase 4: a torre partida pede a caixa")
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(4096, 112))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > TORRE_Y, "sem caixa nao alcanca o alto da torre (y=%.0f)" % mundo.player().position.y)
	caixa.position = Vector2(4103, 112)
	mundo.reset_player(Vector2(4103, 96))
	await comandos.frames(3)
	await comandos.double_jump_right(40)
	await comandos.frames(40)
	verifica.check(mundo.player().position.y == TORRE_Y, "de cima da caixa alcanca (y=%.0f)" % mundo.player().position.y)
	caixa.reset_to_start()


func _emboscada_avisa_e_morde() -> void:
	print("-- fase 4: a emboscada da travessia")
	Game.partida.player_lives = Game.partida.max_lives
	var emboscada: EmboscadaJacare = mundo.node("Mecanicas/Emboscada1")
	var tronco: TroncoBoiando = mundo.node("Mecanicas/Travessia1c")
	mundo.reset_player(Vector2(tronco.get_rect().get_center().x, NO_TRONCO_Y))
	await _espera_estado(emboscada, "aviso")
	verifica.check(tronco.esta_mordido() and Game.partida.player_lives == Game.partida.max_lives, "primeiro o tronco treme, sem machucar")
	var aviso := await _espera_estado(emboscada, "bote")
	verifica.check(aviso >= 55, "com cerca de 1 s de aviso (%d quadros)" % aviso)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "quem fica perde 1 coracao, e so 1")
	verifica.check(tronco.esta_partido() and not tronco.is_in_group("solid"), "e o tronco se parte")
	mundo.reset_player(Vector2(3330, AGUA_Y))
	await comandos.frames(TroncoBoiando.VOLTA_QUADROS + 5)
	verifica.check(not tronco.esta_partido() and tronco.is_in_group("solid"), "o tronco volta a boiar: ninguem fica preso")


func _emboscada_erra_quem_sai() -> void:
	var emboscada: EmboscadaJacare = mundo.node("Mecanicas/Emboscada2")
	var tronco: TroncoBoiando = mundo.node("Mecanicas/Travessia2c")
	var vizinho: TroncoBoiando = mundo.node("Mecanicas/Travessia2d")
	Game.partida.player_lives = Game.partida.max_lives
	# o pato vem da agua: seco antes, senao no primeiro quadro ele ainda conta como nadando e o jacare
	# marca a agua em vez do tronco (dependia do instante do balanco)
	mundo.reset_player((mundo.node("Itens/Checkpoint5") as Node2D).position)
	await comandos.frames(5)
	mundo.reset_player(Vector2(tronco.get_rect().get_center().x, NO_TRONCO_Y))
	await _espera_estado(emboscada, "aviso")
	mundo.reset_player(Vector2(vizinho.get_rect().get_center().x, NO_TRONCO_Y))
	await _espera_estado(emboscada, "bote")
	verifica.check(tronco.esta_partido() and not vizinho.esta_partido() and Game.partida.player_lives == Game.partida.max_lives,
		"quem pula para o tronco vizinho escapa")


func _ilha_segura() -> void:
	var ilha: Vector2 = mundo.node("Itens/Checkpoint5").position
	mundo.reset_player(ilha)
	for nome: String in ["Emboscada1", "Emboscada2"]:
		var emboscada: EmboscadaJacare = mundo.node("Mecanicas/" + nome)
		await _espera_estado(emboscada, "ronda")
	var atacou := false
	for i in 240:
		await comandos.frames(1)
		atacou = atacou or arvore.get_nodes_in_group("emboscada_jacare").any(func(e: EmboscadaJacare) -> bool: return e.estado == "aviso")
	verifica.check(not atacou, "na ilha ele nunca ataca")


func _bocada_derruba_a_estacada() -> void:
	print("-- fase 4: so a bocada do jacare derruba a estacada")
	var estacada: Estacada = mundo.node("Mecanicas/Estacada")
	var emboscada: EmboscadaJacare = mundo.node("Mecanicas/Emboscada4")
	var tronco: TroncoBoiando = mundo.node("Mecanicas/Travessia4a")
	var ao_lado := Vector2(tronco.get_rect().get_center().x, NO_TRONCO_Y)
	mundo.reset_player(ao_lado)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.x < estacada.position.x, "o pato nao passa por cima")
	Game.partida.debug_invincible = true
	for i in estacada.golpes:
		for q in 420:
			if not tronco.esta_partido() and emboscada.estado == "ronda":
				break
			await comandos.frames(1)
		mundo.reset_player(ao_lado)
		await _espera_estado(emboscada, "aviso")
		await _espera_estado(emboscada, "bote")
		await comandos.frames(3)
	Game.partida.debug_invincible = false
	verifica.check(estacada.caiu() and not estacada.is_in_group("solid"), "duas bocadas nela e ela cai")
	verifica.check(absf(tronco.get_rect().position.x - 412.0 * 16.0) <= 64.0, "a margem segura fica a um pulo do tronco")


func _jacare_dormindo_acorda() -> void:
	print("-- fase 4: pisar perto do jacare que dorme o acorda")
	var jacare: JacareDormindo = mundo.node("Entidades/Dorminhoco1")
	Game.partida.player_lives = Game.partida.max_lives
	mundo.reset_player(jacare.position + Vector2(-60.0, 0.0))
	await comandos.frames(60)
	verifica.check(jacare.estado == "dorme", "de longe ele continua dormindo")
	mundo.reset_player(jacare.position + Vector2(-24.0, 0.0))
	await comandos.frames(4)
	verifica.check(jacare.estado == "aviso" and Game.partida.player_lives == Game.partida.max_lives, "acorda abrindo a boca")
	await comandos.frames(JacareDormindo.AVISO + 4)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "e morde quem ficou")
	await _morde_so_para_a_frente(jacare)
	Game.partida.player_lives = Game.partida.max_lives


## Ele acorda virado para quem pisou; quem salta por cima e cai atras da cauda escapa.
func _morde_so_para_a_frente(jacare: JacareDormindo) -> void:
	for caso: Array in [[30.0, 1, "de frente, ao alcance do focinho"], [-30.0, 0, "atras da cauda"]]:
		await comandos.frames(JacareDormindo.MORDE + 10)
		Game.partida.player_lives = Game.partida.max_lives
		mundo.reset_player(jacare.position + Vector2(30.0, 0.0))
		await comandos.frames(4)
		mundo.reset_player(jacare.position + Vector2(caso[0], 0.0))
		await comandos.frames(JacareDormindo.AVISO + 2)
		var perdidas := Game.partida.max_lives - Game.partida.player_lives
		verifica.check(perdidas == caso[1], "pato %s: %d coracao(oes) a menos (%d)" % [caso[2], caso[1], perdidas])


func _covil_sem_chuva() -> void:
	mundo.reset_player(mundo.node("Itens/Checkpoint8").position)
	await comandos.frames(60)
	var fundo: FundoFase = mundo.node("Fundo")
	var coberto := fundo.trecho_coberto()
	var arena: ArenaChefe = mundo.node("Mecanicas/ArenaChefe")
	verifica.check(mundo.player().position.x > coberto.x and mundo.player().position.x < coberto.y and fundo.usa_luzes(),
		"no covil a chuva para e fica a penumbra")
	verifica.check(coberto.y <= arena.retangulo.position.x and fundo.escuridao_em(arena.retangulo.get_center().x) == 0.0,
		"a arena continua clara e com chuva")
	Game.partida.player_lives = Game.partida.max_lives


## Quadros ate a emboscada chegar ao estado (0 = desistiu depois de 10 s).
func _espera_estado(emboscada: EmboscadaJacare, estado: String) -> int:
	for i in 600:
		if emboscada.estado == estado:
			return i
		await comandos.frames(1)
	verifica.check(false, "%s nunca chegou a '%s'" % [emboscada.name, estado])
	return 0
