class_name SecaoSaidasFechadas
extends RefCounted
## O pato nao pode ficar trancado atras do que ele mesmo moveu ou ligou (inspecao de 2026-12-22): a
## estante que voltava a tapar a passagem, a porta da placa que fechava com a caixa dentro e a comporta
## fechada entre o pato e o ponto de volta. Cada caso foi reproduzido com teclas antes da correcao.

const ESTANTE_Y := 416.0
const PORAO_Y := 496.0
const PORTA_X := 4800.0  # PortaDoPorao, lado de dentro a esquerda
const COMPORTA_X := 4320.0  # borda direita da ComportaSaida do claustro
const ESPERA_DA_GUARDA := 80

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
	await _estante_da_passagem()
	await _porao_do_viveiro()
	await _tanque_de_saida()
	await _poco_sem_checkpoint()
	Game.go_to_menu()
	await mundo.wait_room("menu")


func _abrir_fase(id: String) -> void:
	Game.estado.game_state = "playing"
	Game.room_goto(id)
	await mundo.wait_level()
	mundo.parar_inimigos()
	Game.partida.debug_invincible = true
	await comandos.frames(2)


func _esperar(pronto: Callable, limite: int) -> void:
	for i in limite:
		if pronto.call():
			return
		await comandos.frames(1)


func _estante_da_passagem() -> void:
	print("-- saida fechada: a estante da passagem (fase 5)")
	await _abrir_fase("fase4")
	var estante: EstanteDeslizante = mundo.node("Mecanicas/EstantePassagem")
	var pato := mundo.player()
	var vao := estante.position.x
	for abertura: float in [63.0, 64.0, 100.0]:
		estante.position.x = vao - abertura
		mundo.reset_player(Vector2(estante.position.x - 12.0, ESTANTE_Y))
		await comandos.hold(KEY_RIGHT, 160)
		verifica.check(estante.position.x <= vao - 63.0, "aberta %.0f px, ela nao volta a tapar o vao (%.0f)" % [abertura, estante.position.x])
		await comandos.hold(KEY_LEFT, 12)
		await comandos.double_jump_right(110)
		verifica.check(pato.position.x > vao + EstanteDeslizante.LADO, "e o pato passa de volta (x=%.0f)" % pato.position.x)


## A caixa calca a porta; o pato a empurra para dentro e a porta fecha atras dele, ou dela.
func _porao_do_viveiro() -> void:
	print("-- saida fechada: o porao da placa (fase 10)")
	await _abrir_fase("fase_final")
	var caixa: Caixa = mundo.node("Itens/CaixaDoViveiro")
	var porta: Node2D = mundo.node("Mecanicas/PortaDoPorao")
	var pato := mundo.player()
	await _deixar(caixa, Vector2(4786.5, PORAO_Y), Vector2(4884, PORAO_Y))
	verifica.check(not porta.is_open and caixa.position.distance_to(caixa.corpo.inicio) < 1.0,
		"caixa trancada no porao volta para o terreo (%s)" % caixa.position)
	await _deixar(caixa, Vector2(4809, PORAO_Y), Vector2(4850, PORAO_Y))
	verifica.check(absf(caixa.position.x - 4809.0) < 1.0, "no vao da porta ela fica de calco (%s)" % caixa.position)
	await _deixar(caixa, Vector2(4180, 416), Vector2(4250, 416))
	verifica.check(absf(caixa.position.x - 4180.0) < 1.0, "no terreo, longe do buraco, ela fica onde esta (%s)" % caixa.position)
	await _deixar(caixa, Vector2(4740, PORAO_Y), Vector2(4760, PORAO_Y))
	verifica.check(not porta.is_open, "o pato esta trancado com a caixa")
	await comandos.hold(KEY_LEFT, 60)
	verifica.check(porta.is_open, "a alavanca de dentro abre a porta")
	var placa: PlacaPressao = mundo.node("Mecanicas/PlacaDoPorao")
	mundo.reset_player(placa.global_position + Vector2(16, 0))
	await comandos.frames(5)
	mundo.reset_player(Vector2(4760, PORAO_Y))
	await comandos.frames(30)
	verifica.check(porta.is_open, "e soltar a placa depois disso nao a fecha mais")
	await comandos.hold(KEY_RIGHT, 60)
	verifica.check(pato.position.x > PORTA_X + 16.0, "o pato sai do porao (x=%.0f)" % pato.position.x)


func _deixar(caixa: Caixa, onde: Vector2, pato: Vector2) -> void:
	caixa.position = onde
	caixa.corpo.vel = Vector2.ZERO
	mundo.reset_player(pato)
	await comandos.frames(ESPERA_DA_GUARDA)


## O registro do fundo fecha a comporta por onde o pato veio: o ponto de volta tem de ficar depois dela,
## mesmo se ele pulou por cima dos checkpoints (invisiveis) do caminho.
func _tanque_de_saida() -> void:
	print("-- saida fechada: o terceiro tanque do claustro (fase 6)")
	await _abrir_fase("fase5")
	var registro: AcionadorToque = mundo.node("Mecanicas/RegistroSaida")
	var tanque: TanqueAgua = mundo.node("Agua/TanqueSaida")
	var pato := mundo.player()
	# ele ja esteve no tanque e voltou para pegar um checkpoint de tras: girar vale mesmo assim
	mundo.reset_player(mundo.node("Itens/CheckpointTanque").position)
	await comandos.frames(3)
	verifica.check(Game.partida.checkpoint_pos.x > COMPORTA_X and not registro.girado, "entrar no tanque ja pega o ponto de volta dele")
	Game.partida.set_checkpoint(Vector2(3672, 256))
	mundo.reset_player(registro.global_position)
	await comandos.frames(3)
	verifica.check(registro.girado and Game.partida.checkpoint_pos.x > COMPORTA_X,
		"girar o registro traz o ponto de volta para este lado (%s)" % Game.partida.checkpoint_pos)
	await comandos.frames(200)
	pato.dano.reaparecer(false)
	await comandos.frames(150)
	verifica.check(registro.girado and pato.position.x > COMPORTA_X and pato.corpo.swim == "surface",
		"reaparecendo no tanque cheio o pato boia, sem girar o registro (%s)" % pato.position)
	verifica.check(tanque.get_rect().position.y - pato.position.y < 0.0, "e fica na linha da agua")


## Sem nenhum checkpoint pego, o ponto de volta era o inicio da fase, no fundo do poco cheio.
func _poco_sem_checkpoint() -> void:
	print("-- saida fechada: o poco cheio sem checkpoint (fase 9)")
	await _abrir_fase("fase8")
	var agua: AguaPoco = mundo.node("Agua/AguaDoPoco")
	var pato := mundo.player()
	Game.partida.has_checkpoint = false
	mundo.reset_player(mundo.node("Mecanicas/Registro1").global_position)
	await comandos.frames(3)
	mundo.reset_player(Vector2(616, 2720))
	await _esperar(func() -> bool: return agua.parado(), 700)
	pato.dano.reaparecer(false)
	await comandos.frames(30)
	verifica.check(absf(pato.position.y - agua.surface_y() - NadoPato.FLOAT_DEPTH) < 3.0,
		"o pato reaparece boiando em cima (%s, agua em %.0f)" % [pato.position, agua.surface_y()])
	Game.partida.debug_invincible = false
