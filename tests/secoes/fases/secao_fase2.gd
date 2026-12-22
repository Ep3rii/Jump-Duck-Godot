class_name SecaoFase2
extends RefCounted
## Fase 3 do jogo (id fase2): o brejo (nado, folego, caixa boiando, raizes, palafitas,
## canal em penumbra e jacares). As bolhas, a canoa e o portao (2026-12-21) ficam em SecaoFase2Novidades.

## Linha d'agua de todos os lagos da fase (brejo_longo_partes/relevo.py: BASE * 16).
const AGUA_Y := 432.0
const BOIANDO_Y := 438.0  # o pe do pato fica 6 px abaixo dela
const BARRANCO_Y := 368.0
const CAIXA_ANDOU := 107 * 16.0  # quanto o trecho da caixa foi para a direita quando a fase cresceu

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _jacare1: Node2D
var _jacare2: Node2D
var _novidades: SecaoFase2Novidades


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	_novidades = SecaoFase2Novidades.new(contexto)


func rodar() -> void:
	_brejo_carregado()
	await _boiar_e_mergulhar()
	await _flor_e_folego()
	await _margem_e_caixa_boiando()
	await _raizes_de_mangue()
	await _ar_nos_bolsoes()
	await _tabua_podre()
	await _novidades.rodar()
	await _penumbra_sem_chuva()
	await _jacare()
	await _saida()


func _brejo_carregado() -> void:
	print("-- fase 3 (o brejo)")
	verifica.check(Game.estado.current_level_name == "fase2" and Game.partida.total_collectibles == 9, "fase 3 carregada com 9 flores")
	verifica.check(Game.sala.room_width == 9088, "brejo longo (%d px)" % Game.sala.room_width)
	var sapo := mundo.node("Dicas/Sapo")
	verifica.check(sapo != null and sapo.bicho == "sapo" and arvore.get_nodes_in_group("dica").is_empty(),
		"um sapo conta a historia da aldeia, sem placa")
	verifica.check(Array(sapo.falas).all(func(fala: String) -> bool: return not fala.contains("JACAR") and not fala.contains("FUNDO")),
		"e nao entrega como passar pelos jacares")
	var clima := (mundo.node("Ambiente") as Ambiente).clima
	verifica.check(clima.tipo == "chuva" and clima.particulas.size() == ClimaAmbiente.GOTAS,
		"no brejo cai uma chuvinha (%s)" % clima.tipo)
	verifica.check(Game.fases.lista[Game.fases.indice("fase2")]["name"] == "O BREJO", "a fase 3 se chama O BREJO")
	verifica.check((mundo.node("Ambiente") as Ambiente).tipo == TipoAmbiente.Tipo.BREJO and mundo.node("Fundo").tema == TemasFundo.Tema.BREJO,
		"brejo inteiro: vaga-lumes, nevoa e a paisagem do brejo")
	verifica.check(arvore.get_nodes_in_group("agua").all(func(a: AguaFase) -> bool: return a.estilo == "brejo"), "agua turva do brejo")
	verifica.check((mundo.node("Terreno") as TileMapLayer).tile_set.resource_path.ends_with("brejo_solida.tres"), "chao de lama do brejo")
	var inimigos := arvore.get_nodes_in_group("enemy")
	verifica.check(inimigos.size() == 11 and not inimigos.any(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn")),
		"9 jacares e 2 cobras, sem aguia (%d)" % inimigos.size())
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 9, "nove checkpoints")
	_jacare1 = mundo.node("Entidades/Jacare1")
	_jacare2 = mundo.node("Entidades/Jacare2")
	for inimigo: Node2D in inimigos:  # fora do caminho enquanto testa o nado
		inimigo.set_physics_process(false)
		inimigo.position = Vector2(-500, 0)


func _boiar_e_mergulhar() -> void:
	# boiar: cair de 100 px na agua nao machuca e o pato fica na linha d'agua
	mundo.reset_player(Vector2(824, AGUA_Y - 100.0))
	await comandos.frames(90)
	verifica.check(mundo.player().corpo.swim == "surface" and absf(mundo.player().position.y - BOIANDO_Y) < 0.6,
		"cai na agua e boia (y=%.1f, %s)" % [mundo.player().position.y, mundo.player().corpo.swim])
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "cair na agua nao machuca")

	# mergulhar, gastar folego, voltar e respirar
	await comandos.play(40, [KEY_DOWN])
	verifica.check(mundo.player().corpo.swim == "dive" and mundo.player().position.y > AGUA_Y + 26.0, "BAIXO mergulha (y=%.0f)" % mundo.player().position.y)
	verifica.check(mundo.player().corpo.air < CorpoPato.AIR_MAX and Game.partida.show_air, "folego gasta mergulhado e aparece no HUD")
	await comandos.frames(120)
	verifica.check(mundo.player().corpo.swim == "surface", "sem apertar nada volta a superficie")
	await comandos.frames(100)
	verifica.check(mundo.player().corpo.air == CorpoPato.AIR_MAX, "na superficie o folego volta")


func _flor_e_folego() -> void:
	# pedido 2026-12-13: nenhuma flor no fundo d'agua
	verifica.check(mundo.flores_debaixo_dagua() == 0, "nenhuma flor no fundo dos lagos")

	# sem folego: perde 1 coracao e volta a superficie
	mundo.reset_player(Vector2(712, BOIANDO_Y))
	await comandos.play(10, [KEY_DOWN])
	mundo.player().corpo.air = 8
	await comandos.play(20, [KEY_DOWN])
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "sem folego perde 1 coracao")
	verifica.check(mundo.player().corpo.swim == "surface" and mundo.player().corpo.air == CorpoPato.AIR_MAX, "e volta a superficie com folego")
	await comandos.frames(130)


func _margem_e_caixa_boiando() -> void:
	# sair da agua pulando para a margem
	mundo.reset_player(Vector2(236, BOIANDO_Y))
	await comandos.play(55, [KEY_LEFT], {2: KEY_SPACE})  # (com a pausa de 0,2 s no pico)
	verifica.check(mundo.player().corpo.swim == "none" and mundo.player().position.y == AGUA_Y and mundo.player().position.x < 224.0,
		"ESPACO sai da agua para a margem (%s)" % [mundo.player().position])

	# a caixa boia e vira degrau para o barranco das palafitas
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(4030 + CAIXA_ANDOU, BOIANDO_Y))
	caixa.position = Vector2(4060 + CAIXA_ANDOU, AGUA_Y + 4.0)
	await comandos.play(200, [KEY_RIGHT])
	verifica.check(absf(caixa.position.y - AGUA_Y - 4.0) < 0.6 and caixa.position.x > 4130.0 + CAIXA_ANDOU,
		"nadando empurra a caixa boiando ate o barranco (%s)" % caixa.position)
	var encostada := caixa.position
	caixa.position = Vector2(-300, AGUA_Y)  # tira a caixa para testar sem ela
	mundo.reset_player(Vector2(4124 + CAIXA_ANDOU, BOIANDO_Y))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > BARRANCO_Y, "da agua, sem caixa, nao alcanca o barranco (y=%.0f)" % mundo.player().position.y)
	caixa.position = encostada
	mundo.reset_player(encostada - Vector2(0, 16))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == BARRANCO_Y, "de cima da caixa boiando alcanca (y=%.0f)" % mundo.player().position.y)


func _raizes_de_mangue() -> void:
	mundo.reset_player(Vector2(1544, BOIANDO_Y))
	await comandos.play(60, [KEY_RIGHT])
	verifica.check(mundo.player().position.x < 1564.0, "as raizes bloqueiam na superficie (x=%.0f)" % mundo.player().position.x)
	await comandos.play(110, [KEY_DOWN, KEY_RIGHT])
	await comandos.frames(60)
	verifica.check(mundo.player().position.x > 1608.0, "mergulhando passa por baixo das raizes (x=%.0f)" % mundo.player().position.x)


## Dos dois lados da ilhota de cada flor que fica entre paredes da para subir e respirar.
func _ar_nos_bolsoes() -> void:
	print("-- fase 3: ar nos bolsoes")
	for nome: String in ["Flor3", "Flor4", "Flor8"]:
		var flor: Vector2 = mundo.node("Itens/" + nome).position
		for x: float in [flor.x - 25.0, flor.x + 41.0]:
			mundo.reset_player(Vector2(x, AGUA_Y + 60.0))
			await comandos.frames(110)
			verifica.check(mundo.player().corpo.swim == "surface", "%s: sobe para respirar em x %.0f" % [nome, x])


func _tabua_podre() -> void:
	print("-- fase 3: tabua podre e passarela")
	var tabua: Node2D = mundo.node("Mecanicas/TabuaPodre1")
	mundo.reset_player(tabua.position + Vector2(16, -16))
	await comandos.frames(12)
	verifica.check(tabua.state == "tremendo" and tabua.som_do_chao() == "madeira", "a tabua podre estala ao pisar (%s)" % tabua.state)
	await comandos.frames(60)
	verifica.check(tabua.state == "caindo" and mundo.player().position.y > tabua.position.y, "e cai com o pato")
	var passarela: Passarela = mundo.node("Mecanicas/PassarelaA")
	mundo.reset_player(passarela.position + Vector2(40, -16))
	await comandos.frames(90)
	verifica.check(mundo.player().position.y == passarela.position.y - 16.0, "a passarela inteira aguenta")


## Decisao do dono (2026-12-21): canal em penumbra, com o cenario visivel, e sem chuva.
func _penumbra_sem_chuva() -> void:
	print("-- fase 3: canal em penumbra")
	var fundo: FundoFase = mundo.node("Fundo")
	var luz: PeliculaLuz = mundo.node("Luz")
	verifica.check(not fundo.usa_luzes() and luz.ambiente().r > 0.8, "fora do canal continua claro")
	mundo.reset_player(mundo.node("Itens/Checkpoint8").position)
	await comandos.frames(90)
	verifica.check(luz.ambiente().is_equal_approx(FundoFase.LUZ_PENUMBRA) and luz.ambiente().g > 0.5, "no canal: penumbra (%s)" % luz.ambiente())
	verifica.check(luz.coletar().any(func(l: Array) -> bool: return l[1] >= 60.0), "o lampiao da ilha acende")
	var coberto := fundo.trecho_coberto()
	var vista := Rect2(Game.sala.cam_pos, Game.sala.view_size)
	verifica.check(coberto.x < vista.position.x and coberto.y > vista.end.x, "nao chove dentro da caverna (%s)" % coberto)


func _jacare() -> void:
	# jacare: pisao na superficie derrota; mergulhado nao pode ser pisado; encostar morde
	Game.partida.player_lives = Game.partida.max_lives
	_jacare1.state = "surface"
	_jacare1.position = Vector2(1100, _jacare1._target_y())
	_jacare1.set_physics_process(true)
	await comandos.frames(3)
	verifica.check(_jacare1.stompable, "jacare na superficie pode ser pisado")
	verifica.check(_jacare1.derrota_inicio() >= 0, "jacare tem os 16 quadros de derrota na tira")
	mundo.reset_player(Vector2(_jacare1.position.x, AGUA_Y - 34.0))
	mundo.player().corpo.spdv = 3.0
	await comandos.frames(10)
	verifica.check(not is_instance_valid(_jacare1) or _jacare1.is_queued_for_deletion() or _jacare1.derrotado, "pisao derrota o jacare")
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "pisao no jacare nao machuca")
	_jacare2.position = Vector2(2830, BOIANDO_Y)
	_jacare2.state = "dive"
	_jacare2._timer = 300
	_jacare2.velocidade = 0.0
	_jacare2.set_physics_process(true)
	await comandos.frames(60)
	verifica.check(not _jacare2.stompable, "jacare mergulhado nao pode ser pisado")
	_jacare2.state = "surface"
	await comandos.frames(60)
	mundo.reset_player(Vector2(2816, BOIANDO_Y))
	await comandos.frames(10)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "encostar no jacare machuca")


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase2"), "saida conclui a fase 2 e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
