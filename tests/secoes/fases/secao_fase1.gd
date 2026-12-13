class_name SecaoFase1
extends RefCounted
## Fase 2 do jogo (id fase1): caminho da fazenda ao brejo.

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	torre = contexto.torre


func rodar() -> void:
	await _buraco_sem_fundo()
	await _caixa_no_paredao()
	await _muro_e_guardas_de_caixa()
	await _raposa_do_patamar()
	await _plataforma_movel()
	await _transicao_para_o_brejo()
	await _saida()


func _buraco_sem_fundo() -> void:
	print("-- fase 2 (caminho: da fazenda ao brejo)")
	verifica.check(Game.estado.current_level_name == "fase1" and Game.partida.total_collectibles == 4, "fase 1 carregada com 4 flores")
	verifica.check(Game.audio.musica_atual == "caminho", "o caminho toca a musica dele (%s)" % Game.audio.musica_atual)
	verifica.check(Game.audio.ambiente_atual == "fazenda", "no caminho soam a brisa e os passarinhos (%s)" % Game.audio.ambiente_atual)
	verifica.check((mundo.node("Ambiente") as Ambiente).clima.tipo == "", "no caminho nao chove")
	var par: Node = mundo.node("Parallax")
	verifica.check(par.mostrar_torre, "torre aparece ao fundo")
	verifica.check(par.hora == 1 and par.torre_distancia == 1, "fase 1: dia claro, torre longe")

	# buraco sem fundo: perde vida e volta ao inicio
	mundo.reset_player(Vector2(256, 304))
	await comandos.play(60, [KEY_RIGHT])
	await comandos.frames(60)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1 and mundo.player().position.x < 100.0,
		"cair no buraco custa 1 vida e volta ao inicio")


func _caixa_no_paredao() -> void:
	# caixa 1: o ressalto vai ate o paredao; empurrada, ela para encostada nele; paredao so com ela
	var c1: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(500, 288))
	await comandos.play(150, [KEY_RIGHT])
	await comandos.frames(30)
	verifica.check(c1.position.y == 288.0 and absf(c1.position.x - 632.0) <= 1.0,
		"caixa empurrada pelo ressalto para encostada no paredao (%s)" % [c1.position])
	mundo.reset_player(Vector2(500, 288))
	await comandos.double_jump_right(80)
	verifica.check(mundo.player().position.y > 230.0, "do ressalto nao alcanca o planalto (y=%.0f)" % mundo.player().position.y)
	c1.position = Vector2(632, 288)
	mundo.reset_player(Vector2(632, 272))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 224.0, "com a caixa no pe do paredao, sobe (y=%.0f)" % mundo.player().position.y)


func _muro_e_guardas_de_caixa() -> void:
	# a porta e a placa de pressao sairam (so na torre): um muro de 4 que so se sobe com a caixa
	var cena := arvore.current_scene
	verifica.check(cena.get_node_or_null("Mecanicas/Porta1") == null and cena.get_node_or_null("Mecanicas/Placa1") == null,
		"fase 2 sem porta nem placa de pressao")
	mundo.reset_player(Vector2(890, 224))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.x < 912.0, "sem a caixa o muro nao se pula (x=%.0f)" % mundo.player().position.x)
	var c2: Caixa = mundo.node("Itens/Caixa2")
	c2.position = Vector2(896, 224)
	mundo.reset_player(Vector2(896, 208))
	await comandos.frames(2)
	await percurso.hop_to(928.0, 160.0)
	verifica.check(mundo.player().position.y == 160.0, "de cima da caixa sobe o muro (y=%.0f)" % mundo.player().position.y)
	await comandos.play(70, [KEY_RIGHT])
	await comandos.frames(40)
	verifica.check(mundo.player().position.x > 950.0 and Game.partida.player_lives == Game.partida.max_lives,
		"e desce do outro lado pelo degrau sem dano (%s)" % [mundo.player().position])

	print("-- fase 2: guardas de caixa (caixa perdida volta ao inicio)")
	verifica.check(cena.get_node_or_null("Mecanicas/GuardaCaixa1") != null and cena.get_node_or_null("Mecanicas/GuardaCaixa2") != null,
		"guardas das duas caixas")
	c2.position = Vector2(928, 160)  # parada no topo do muro
	mundo.reset_player(Vector2(760, 224))
	await comandos.frames(70)
	verifica.check(c2.position == Vector2(872, 224), "caixa parada no topo do muro volta ao inicio (%s)" % [c2.position])
	c2.position = Vector2(1040, 272)
	mundo.reset_player(Vector2(928, 160))  # pato do outro lado: a guarda nao mexe
	await comandos.frames(70)
	verifica.check(c2.position == Vector2(1040, 272), "com o pato fora do lado da guarda a caixa fica (%s)" % [c2.position])
	c2.position = Vector2(872, 224)
	var c1b: Caixa = mundo.node("Itens/Caixa1")
	c1b.position = Vector2(680, 224)  # no planalto, fora do alcance do pato embaixo
	mundo.reset_player(Vector2(560, 288))
	await comandos.frames(70)
	verifica.check(c1b.position == Vector2(520, 288), "caixa 1 presa no planalto volta ao inicio (%s)" % [c1b.position])


func _raposa_do_patamar() -> void:
	# raposa 2 guarda o patamar: arremessar a caixa 3
	var fox2: Node2D = mundo.node("Entidades/Raposa2")
	var c3: Caixa = mundo.node("Itens/Caixa3")
	c3.position = Vector2(1060, 272)
	mundo.reset_player(Vector2(1044, 272))
	mundo.player().corpo.xscale = 1
	fox2.position = Vector2(1150, 256)
	fox2.start_x = 1150.0
	await comandos.frames(2)
	await comandos.press_key(KEY_X)
	verifica.check(mundo.player().corpo.carrying == c3, "pega a caixa 3")
	mundo.reset_player(Vector2(1092, 272))
	mundo.player().corpo.carrying = c3
	mundo.player().corpo.xscale = 1
	fox2.position = Vector2(1150, 256)
	verifica.check(fox2.derrota_inicio() >= 0, "raposa do patamar tem a animacao de derrota")
	await comandos.press_key(KEY_X)
	for i in 60:
		await comandos.frames(1)
		if not is_instance_valid(fox2) or fox2.is_queued_for_deletion() or fox2.derrotado:
			break
	verifica.check(not is_instance_valid(fox2) or fox2.is_queued_for_deletion() or fox2.derrotado, "caixa arremessada derrota a raposa do patamar")
	c3.position = Vector2(1000, 272)  # tira a caixa do caminho
	mundo.reset_player(Vector2(1100, 272))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > 216.0, "do chao baixo nao alcanca o alto (y=%.0f)" % mundo.player().position.y)
	mundo.reset_player(Vector2(1176, 256))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == 208.0, "do patamar alcanca o alto (y=%.0f)" % mundo.player().position.y)


func _plataforma_movel() -> void:
	# plataforma movel atravessa o buraco largo
	var plat: Node2D = mundo.node("Mecanicas/PlataformaMovel")
	for i in 600:
		await comandos.frames(1)
		if plat._t == 0.0 and plat._wait > 0:
			break
	mundo.reset_player(Vector2(plat.position.x + 24.0, 192))
	for i in 600:
		await comandos.frames(1)
		if plat._t == 1.0:
			break
	await comandos.play(40, [KEY_RIGHT])
	await comandos.frames(20)
	verifica.check(mundo.player().position.x > 1616.0 and mundo.player().position.y == 192.0,
		"plataforma leva ate o outro lado (%s)" % [mundo.player().position])


func _transicao_para_o_brejo() -> void:
	print("-- fase 2: transicao gradual da fazenda para o brejo")
	var amb: Ambiente = mundo.node("Ambiente")
	verifica.check(amb.tipo != TipoAmbiente.Tipo.BREJO, "a fase 2 nao vira brejo inteira (tipo %d)" % amb.tipo)
	verifica.check(mundo.node("TerrenoUmido") != null and mundo.node("TerrenoSeguinte") != null
		and (mundo.node("TerrenoSeguinte") as TileMapLayer).tile_set.resource_path.ends_with("brejo_solida.tres"),
		"o chao vai ficando umido e termina na lama do brejo")
	verifica.check(mundo.node("Parallax").tema_seguinte >= 0 and mundo.node("Parallax").transicao >= 1000.0,
		"a paisagem muda aos poucos ao longo da fase (transicao %.0f)" % mundo.node("Parallax").transicao)
	await comandos.frames(3)
	var lama: Vector2i = (mundo.node("TerrenoSeguinte") as TileMapLayer).get_used_cells()[0]
	var sobre_lama := Vector2(lama.x * 16 + 8, lama.y * 16 - 24)
	verifica.check(amb.bichos.tipo_em(sobre_lama) == TipoAmbiente.Tipo.BREJO and amb.bichos.tipo_em(Vector2(200, 250)) != TipoAmbiente.Tipo.BREJO,
		"bichos pelo chao: vaga-lume sobre a lama do brejo, borboleta no comeco da fase")


func _saida() -> void:
	# saida
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase1"), "saida conclui a fase 2 e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
