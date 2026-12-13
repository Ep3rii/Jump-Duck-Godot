class_name SecaoFase2
extends RefCounted
## Fase 3 do jogo (id fase2): o brejo (nado, folego, caixa boiando, raizes e jacares).

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _jacare1: Node2D
var _jacare2: Node2D


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_brejo_carregado()
	await _boiar_e_mergulhar()
	await _flor_e_folego()
	await _margem_e_caixa_boiando()
	await _raizes_de_mangue()
	await _jacare()
	await _saida()


func _brejo_carregado() -> void:
	print("-- fase 3 (o brejo)")
	verifica.check(Game.estado.current_level_name == "fase2" and Game.partida.total_collectibles == 4, "fase 3 carregada com 4 flores")
	var sapo := mundo.node("Dicas/Sapo")
	verifica.check(sapo != null and sapo.bicho == "sapo" and sapo.falas.size() >= 2 and arvore.current_scene.get_node_or_null("Dicas/Dica1") == null,
		"no brejo um sapo avisa dos jacares (no lugar da placa)")
	var clima := (mundo.node("Ambiente") as Ambiente).clima
	verifica.check(clima.tipo == "chuva" and clima.particulas.size() == ClimaAmbiente.GOTAS,
		"no brejo cai uma chuvinha (%s)" % clima.tipo)
	verifica.check(Game.fases.lista[Game.fases.indice("fase2")]["name"] == "O BREJO", "a fase 3 se chama O BREJO")
	verifica.check((mundo.node("Ambiente") as Ambiente).tipo == TipoAmbiente.Tipo.BREJO and mundo.node("Parallax").tema == 12,
		"brejo inteiro: vaga-lumes, nevoa e a paisagem do brejo")
	verifica.check(arvore.get_nodes_in_group("agua").all(func(a: AguaFase) -> bool: return a.estilo == "brejo"), "agua turva do brejo")
	var terreno_b: TileMapLayer = mundo.node("Terreno")
	verifica.check(terreno_b.tile_set.resource_path.ends_with("brejo_solida.tres"), "chao de lama do brejo")
	var raizes: Node2D = mundo.node("Mecanicas/RaizesMangue1")
	var sem_coluna := true
	for y in 22:
		sem_coluna = sem_coluna and terreno_b.get_cell_source_id(Vector2i(68, y)) == -1 and terreno_b.get_cell_source_id(Vector2i(69, y)) == -1
	verifica.check(raizes != null and sem_coluna, "a coluna de pedra virou raizes de mangue")
	verifica.check(arvore.get_nodes_in_group("tronco_boiando").size() == 2, "dois troncos boiando no brejo")
	_jacare1 = mundo.node("Entidades/Jacare1")
	_jacare2 = mundo.node("Entidades/Jacare2")
	# jacares fora do caminho enquanto testa o nado
	for j in [_jacare1, _jacare2]:
		j.set_physics_process(false)
		j.position = Vector2(-500, 0)


func _boiar_e_mergulhar() -> void:
	# boiar: cair de 100 px na agua nao machuca e o pato fica na linha d'agua
	mundo.reset_player(Vector2(300, 200))
	await comandos.frames(90)
	verifica.check(mundo.player().corpo.swim == "surface" and absf(mundo.player().position.y - 310.0) < 0.6,
		"cai na agua e boia (y=%.1f, %s)" % [mundo.player().position.y, mundo.player().corpo.swim])
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "cair na agua nao machuca")

	# mergulhar, gastar folego, voltar e respirar
	await comandos.play(40, [KEY_DOWN])
	verifica.check(mundo.player().corpo.swim == "dive" and mundo.player().position.y > 330.0, "BAIXO mergulha (y=%.0f)" % mundo.player().position.y)
	verifica.check(mundo.player().corpo.air < CorpoPato.AIR_MAX and Game.partida.show_air, "folego gasta mergulhado e aparece no HUD")
	await comandos.frames(120)
	verifica.check(mundo.player().corpo.swim == "surface", "sem apertar nada volta a superficie")
	await comandos.frames(100)
	verifica.check(mundo.player().corpo.air == CorpoPato.AIR_MAX, "na superficie o folego volta")


func _flor_e_folego() -> void:
	# flor no fundo do lago
	mundo.reset_player(Vector2(328, 310))
	var before := Game.partida.current_collectibles
	await comandos.play(80, [KEY_DOWN])
	verifica.check(Game.partida.current_collectibles == before + 1, "mergulhando pega a flor do fundo")
	await comandos.frames(120)

	# sem folego: perde 1 coracao e volta a superficie
	mundo.reset_player(Vector2(250, 310))
	await comandos.play(10, [KEY_DOWN])
	mundo.player().corpo.air = 8
	await comandos.play(20, [KEY_DOWN])
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "sem folego perde 1 coracao")
	verifica.check(mundo.player().corpo.swim == "surface" and mundo.player().corpo.air == CorpoPato.AIR_MAX, "e volta a superficie com folego")
	await comandos.frames(130)


func _margem_e_caixa_boiando() -> void:
	# sair da agua pulando para a margem
	mundo.reset_player(Vector2(220, 310))
	await comandos.play(55, [KEY_LEFT], {2: KEY_SPACE})  # (com a pausa de 0,2 s no pico)
	verifica.check(mundo.player().corpo.swim == "none" and mundo.player().position.y == 304.0 and mundo.player().position.x < 208.0,
		"ESPACO sai da agua para a margem (%s)" % [mundo.player().position])

	# caixa boia e vira degrau para o patamar
	var cx: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(484, 304))
	await comandos.play(70, [KEY_RIGHT])
	await comandos.frames(60)
	verifica.check(absf(cx.position.y - 308.0) < 0.6 and cx.is_in_group("solid"), "caixa empurrada para o lago boia (y=%.1f)" % cx.position.y)
	mundo.reset_player(Vector2(cx.position.x - 15.0, 310))
	await comandos.play(260, [KEY_RIGHT])
	verifica.check(cx.position.x > 780.0, "nadando empurra a caixa pelo lago (x=%.0f)" % cx.position.x)
	mundo.reset_player(Vector2(796, 310))
	cx.position = Vector2(-300, 308)  # tira a caixa para testar sem ela
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 245.0, "da agua, sem caixa, nao alcanca o patamar (y=%.0f)" % mundo.player().position.y)
	cx.position = Vector2(808, 308)
	await comandos.frames(10)
	mundo.reset_player(Vector2(808, 292))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 240.0, "de cima da caixa boiando alcanca o patamar (y=%.0f)" % mundo.player().position.y)


func _raizes_de_mangue() -> void:
	# raizes de mangue (no lugar da coluna de pedra): so mergulhando
	mundo.reset_player(Vector2(1060, 310))
	await comandos.play(60, [KEY_RIGHT])
	verifica.check(mundo.player().position.x < 1082.0, "as raizes bloqueiam na superficie (x=%.0f)" % mundo.player().position.x)
	await comandos.play(150, [KEY_DOWN, KEY_RIGHT])
	await comandos.frames(60)
	verifica.check(mundo.player().position.x > 1120.0, "mergulhando passa por baixo das raizes (x=%.0f)" % mundo.player().position.x)


func _jacare() -> void:
	# jacare: pisao na superficie derrota; mergulhado nao pode ser pisado; encostar morde
	_jacare1.state = "surface"
	_jacare1.position = Vector2(664, _jacare1._target_y())
	_jacare1.set_physics_process(true)
	await comandos.frames(3)
	verifica.check(_jacare1.stompable, "jacare na superficie pode ser pisado")
	verifica.check(_jacare1.derrota_inicio() >= 0, "jacare tem os 16 quadros de derrota na tira")
	mundo.reset_player(Vector2(_jacare1.position.x, 270))
	mundo.player().corpo.spdv = 3.0
	await comandos.frames(10)
	verifica.check(not is_instance_valid(_jacare1) or _jacare1.is_queued_for_deletion() or _jacare1.derrotado, "pisao derrota o jacare")
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "pisao no jacare nao machuca")
	_jacare2.position = Vector2(1208, 310)
	_jacare2.state = "dive"
	_jacare2._timer = 300
	_jacare2.velocidade = 0.0
	_jacare2.set_physics_process(true)
	await comandos.frames(60)
	verifica.check(not _jacare2.stompable, "jacare mergulhado nao pode ser pisado")
	_jacare2.state = "surface"
	await comandos.frames(60)
	mundo.reset_player(Vector2(1194, 310))
	await comandos.frames(10)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "encostar no jacare machuca")


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase2"), "saida conclui a fase 2 e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
