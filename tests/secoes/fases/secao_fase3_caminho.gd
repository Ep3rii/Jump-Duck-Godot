class_name SecaoFase3Caminho
extends RefCounted
## Fase 4 do jogo (id fase3): o caminho ate a arena (2026-12-21): a sombra que so aparece, a caixa da torre
## partida, a emboscada da travessia (1 coracao, 1 s de aviso, ilhas seguras) e o covil sem chuva.

const AGUA_Y := 304.0
const NO_TRONCO_Y := 298.0
const TORRE_Y := 48.0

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
	await _caixa_na_torre_partida()
	await _emboscada_avisa_e_morde()
	await _emboscada_erra_quem_sai()
	await _ilha_segura()
	await _covil_sem_chuva()


func _territorio() -> void:
	print("-- fase 4: territorio do jacare")
	verifica.check(Game.sala.room_width == 6400, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("dica").is_empty(), "sem placa: os rastros contam a historia")
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 6, "seis checkpoints")
	var aguias := arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(aguias.is_empty(), "sem aguia")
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


func _caixa_na_torre_partida() -> void:
	print("-- fase 4: a torre partida pede a caixa")
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(2540, 112))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > TORRE_Y, "sem caixa nao alcanca o alto da torre (y=%.0f)" % mundo.player().position.y)
	caixa.position = Vector2(2551, 112)
	mundo.reset_player(Vector2(2551, 96))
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


func _covil_sem_chuva() -> void:
	mundo.reset_player(mundo.node("Itens/Checkpoint6").position)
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
