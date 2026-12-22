class_name SecaoFase2Novidades
extends RefCounted
## Fase 3 do jogo (id fase2), alongada em 2026-12-21: as bolhas que devolvem o folego nos tuneis, a canoa a
## remo (decisao do dono: fica onde o pato a deixar) e o portao da aldeia, com a chave na casa do lago.

const T := 16.0
const AGUA_Y := 432.0
const NA_CANOA_Y := AGUA_Y - Canoa.FUNDO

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
	mundo.parar_inimigos()
	_estacas_atravessam_a_superficie()
	await _bolhas_devolvem_o_folego()
	await _tunel_maior_que_um_folego()
	await _canoa_a_remo()
	await _jacare_barra_a_canoa()
	await _chave_abre_o_portao()


func _bolhas_devolvem_o_folego() -> void:
	print("-- fase 3: as bolhas devolvem o folego")
	var bolhas: ColunaDeBolhas = mundo.node("Mecanicas/Bolhas2")
	var p := mundo.player()
	mundo.reset_player(bolhas.position + Vector2(8.0, -16.0))
	await _mergulhado_com(60)
	await comandos.hold(KEY_DOWN, 60)
	verifica.check(p.corpo.swim == "dive" and p.corpo.air > 250, "mergulhado nelas o folego enche (%d)" % p.corpo.air)
	mundo.reset_player(bolhas.position + Vector2(56.0, -16.0))
	await _mergulhado_com(200)
	await comandos.hold(KEY_DOWN, 60)
	verifica.check(p.corpo.air < 160, "fora delas ele continua gastando (%d)" % p.corpo.air)


func _mergulhado_com(folego: int) -> void:
	await comandos.hold(KEY_DOWN, 4)
	mundo.player().corpo.swim = "dive"
	mundo.player().corpo.air = folego


func _tunel_maior_que_um_folego() -> void:
	var morro := Vector2(195 * T, 223 * T)
	verifica.check((morro.y - morro.x) / NadoPato.DIVE_SPEED > CorpoPato.AIR_MAX, "um folego so nao atravessa o tunel do mangue")
	mundo.reset_player(Vector2(morro.x - 40.0, AGUA_Y + 6.0))
	await comandos.hold(KEY_RIGHT, 60)
	verifica.check(mundo.player().position.x < morro.x, "e por cima da agua o morro barra (x=%.0f)" % mundo.player().position.x)


func _canoa_a_remo() -> void:
	print("-- fase 3: a canoa vai a remo e fica onde foi deixada")
	var canoa: Canoa = mundo.node("Mecanicas/Canoa")
	var p := mundo.player()
	mundo.reset_player(Vector2(canoa.position.x, NA_CANOA_Y))
	await comandos.frames(60)
	var x0 := canoa.position.x
	verifica.check(p.position.y == NA_CANOA_Y and p.corpo.swim == "none", "o pato fica em pe nela, fora d'agua (y=%.0f)" % p.position.y)
	await comandos.frames(60)
	verifica.check(canoa.position.x == x0, "sem remar ela nao anda")
	await comandos.hold(KEY_RIGHT, 100)
	verifica.check(canoa.position.x > x0 + 80.0 and absf(p.position.x - canoa.position.x) < 24.0, "segurando para a direita ela vai com o pato (%.0f px)" % (canoa.position.x - x0))
	await comandos.frames(90)
	var x1 := canoa.position.x
	mundo.reset_player(Vector2(290 * T, AGUA_Y - T))
	await comandos.frames(120)
	verifica.check(canoa.position.x == x1, "sem o pato ela fica onde parou")


func _jacare_barra_a_canoa() -> void:
	var canoa: Canoa = mundo.node("Mecanicas/Canoa")
	var jacare: Node2D = mundo.node("Entidades/Jacare8")
	mundo.reset_player(Vector2(canoa.position.x, NA_CANOA_Y))
	await comandos.frames(30)
	jacare.position = Vector2(canoa.position.x + 90.0, AGUA_Y + 4.0)
	jacare.state = "surface"
	await comandos.hold(KEY_RIGHT, 120)
	verifica.check(canoa.position.x < jacare.position.x - 24.0, "jacare de cabeca para fora barra a canoa (%.0f px)" % (jacare.position.x - canoa.position.x))
	jacare.state = "dive"
	await comandos.hold(KEY_RIGHT, 90)
	verifica.check(canoa.position.x > jacare.position.x, "mergulhado, ela passa por cima")


func _chave_abre_o_portao() -> void:
	print("-- fase 3: a chave da casa do lago abre o portao da aldeia")
	var portao: Node2D = mundo.node("Mecanicas/PortaoDaAldeia")
	Game.partida.keys = 0
	mundo.reset_player(portao.position + Vector2(-60.0, 0.0))
	await comandos.double_jump_right(90)
	verifica.check(mundo.player().position.x < portao.position.x and not portao.is_open, "sem ela o portao nao abre nem da para pular")
	mundo.reset_player((mundo.node("Itens/ChaveDaAldeia") as Node2D).position)
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1, "a chave fica no telhado da casa do lago")
	mundo.reset_player(portao.position + Vector2(-24.0, 0.0))
	await comandos.hold(KEY_RIGHT, 30)
	await comandos.frames(30)
	verifica.check(portao.is_open, "e abre o portao")


## Revisao da arte (2026-12-22): a espuma abre lugar para cada estaca das palafitas.
func _estacas_atravessam_a_superficie() -> void:
	var estacas: Array[Rect2] = []
	for passarela: Passarela in arvore.get_nodes_in_group("estacas"):
		estacas.append_array(passarela.estacas())
	var cortadas := 0
	var cobertas := 0
	for agua: AguaFase in arvore.get_nodes_in_group("agua"):
		for estaca in estacas:
			var x := estaca.position.x - agua.global_position.x
			if not agua.get_rect().encloses(Rect2(estaca.position.x, agua.surface_y(), estaca.size.x, T)):
				continue
			if estaca.end.y < agua.surface_y() + T:
				continue
			cortadas += 1
			if not agua.vaos.has(Vector2(x, estaca.size.x)):
				cobertas += 1
	verifica.check(cortadas > 0 and cobertas == 0, "%d estacas inteiras na linha da agua (%d cobertas)" % [cortadas, cobertas])
