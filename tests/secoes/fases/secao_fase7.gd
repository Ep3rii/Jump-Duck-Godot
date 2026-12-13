class_name SecaoFase7
extends RefCounted
## Fase 8 do jogo (id fase7): vento forte (escadas vai-e-volta com rajadas e correntes).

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
	await _vento_forte_carregada()
	await _rajada_contra()
	await _corrente1()
	await _rajada_a_favor()
	await _baixo_pulo_na_torre_d()
	await _corrente2_e_torre_de_cima()
	await _salao_embaixo()
	await _saida()


func _vento_forte_carregada() -> void:
	print("-- fase 8: vento forte (escadas vai-e-volta com rajadas e correntes)")
	verifica.check(Game.estado.current_level_name == "fase7" and Game.partida.total_collectibles == 4, "vento forte carregada com 4 flores")
	verifica.check((mundo.node("Ambiente") as Ambiente).clima.tipo == "folhas", "no vento forte voam folhas e gravetos")
	var coruja := mundo.node("Dicas/Coruja")
	verifica.check(coruja != null and coruja.bicho == "coruja", "no vento forte uma coruja avisa da pedra solta")
	verifica.check(mundo.node("EscadasFundo") != null and arvore.current_scene.get_node_or_null("EscadasFrente") == null,
		"escadas vai-e-volta numa camada so")
	var placas := arvore.get_nodes_in_group("dica").filter(func(d): return not "bicho" in d)
	verifica.check(placas.is_empty(), "sem placas: quem avisa da pedra solta e a coruja")
	torre.confere_torre()
	torre.confere_decor_torre(15)
	var rajadas := arvore.get_nodes_in_group("vento").filter(func(v): return v.direcao != 2)
	verifica.check(rajadas.size() >= 4 and rajadas.all(func(v): return v.forca <= 0.5 and v.aceleracao > 0.0 and v.aceleracao < 0.1)
		and rajadas[0].ARTE == "vento_fino", "vento mais suave: rajadas de forca 0,5 que crescem aos poucos, riscos finos")
	await torre.confere_chegada(Vector2(56, 1440))
	mundo.park_birds()


func _rajada_contra() -> void:
	var p := mundo.player()
	print("-- rajada contra no lance")
	mundo.set_gust("Mecanicas/Rajada1", false)
	mundo.reset_player(Vector2(56, 1440))
	await comandos.hold(KEY_RIGHT, 40)
	var calma := p.position
	mundo.set_gust("Mecanicas/Rajada1", true)
	mundo.reset_player(Vector2(56, 1440))
	await comandos.hold(KEY_RIGHT, 40)
	# vento suave (forca 0,5 com rampa): atrasa uns 10 px em 40 quadros, mas atrasa
	verifica.check(calma.y < 1440.0 and p.position.x < calma.x - 8.0 and p.position.y > calma.y,
		"contra a rajada o pato sobe menos o lance (calma %s, rajada %s)" % [calma, p.position])
	mundo.set_gust("Mecanicas/Rajada1", false)
	mundo.reset_player(Vector2(56, 1440))
	var r := await percurso.andar_ate(KEY_RIGHT, func(): return p.position.x >= 178.0, 160)
	verifica.check(p.position.y == 1360.0 and r["no_ar"] == 0 and r["camadas"].keys() == ["EscadasFundo"],
		"na calmaria sobe o lance ate o patamar (%s, %d no ar)" % [p.position, r["no_ar"]])


func _corrente1() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- corrente 1")
	mundo.reset_player(Vector2(280, 1200))
	await comandos.frames(120)
	verifica.check(p.position.y < 992.0, "a corrente levanta o pato acima do patamar da torre D (y=%.0f)" % p.position.y)
	await comandos.hold(KEY_RIGHT, 30)
	await comandos.frames(30)
	verifica.check(p.position.y <= 992.0 and p.position.y >= 930.0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0)
		and Game.partida.player_lives == vidas,
		"sai da corrente no patamar (ou no lance logo acima) sem se machucar (%s)" % [p.position])


func _rajada_a_favor() -> void:
	var p := mundo.player()
	print("-- rajada a favor no patamar")
	mundo.set_gust("Mecanicas/Rajada2", true)
	mundo.reset_player(Vector2(340, 992))
	await comandos.frames(20)
	verifica.check(p.position.x > 340.0, "a rajada empurra o pato parado para a direita (x=%.0f)" % p.position.x)
	mundo.set_gust("Mecanicas/Rajada2", false)


func _baixo_pulo_na_torre_d() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- BAIXO + PULO no 2o lance da torre D")
	mundo.reset_player(Vector2(440, 820))
	await comandos.frames(30)
	verifica.check(p.position.y == 848.0, "pousa no degrau fino do 2o lance (y=%.0f)" % p.position.y)
	await percurso.baixo_pulo(50)
	verifica.check(p.position.y == 896.0 and Game.partida.player_lives == vidas, "desce atraves do lance ate o patamar de baixo (y=%.0f)" % p.position.y)


func _corrente2_e_torre_de_cima() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- corrente 2 e a torre de cima")
	mundo.set_gust("Mecanicas/Rajada3", false)
	mundo.set_gust("Mecanicas/Rajada4", false)
	mundo.reset_player(Vector2(280, 608))
	await comandos.frames(120)
	verifica.check(p.position.y < 400.0, "a corrente 2 levanta o pato acima do patamar 25 (y=%.0f)" % p.position.y)
	await comandos.hold(KEY_LEFT, 30)
	await comandos.frames(20)
	verifica.check(p.position.y <= 400.0 and p.position.y > 340.0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0)
		and Game.partida.player_lives == vidas,
		"sai da corrente no patamar de cima (ou no lance logo acima) (y=%.0f)" % p.position.y)
	mundo.set_gust("Mecanicas/Rajada4", false)
	mundo.reset_player(Vector2(232, 400))
	var r := await percurso.andar_ate(KEY_LEFT, func(): return p.position.x <= 88.0, 200)
	verifica.check(p.position.y == 320.0 and r["no_ar"] == 0, "sobe o lance da torre de cima ate o patamar da parede (%s)" % [p.position])
	r = await percurso.andar_ate(KEY_RIGHT, func(): return p.position.y <= 240.0, 300)
	verifica.check(p.position.y == 240.0 and r["no_ar"] == 0, "na calmaria sobe a torre de cima ate o topo (%s, %d no ar)" % [p.position, r["no_ar"]])


func _salao_embaixo() -> void:
	var p := mundo.player()
	print("-- salao embaixo da torre D (desvio com vida e flor)")
	mundo.set_gust("Mecanicas/Rajada1", false)
	mundo.reset_player(Vector2(200, 1440))
	Game.partida.player_lives = 2
	var flores := Game.partida.current_collectibles
	var r := await percurso.andar_ate(KEY_RIGHT, func(): return p.position.x >= 440.0, 200)
	verifica.check(r["min_y"] == 1440.0 and p.position.x >= 440.0, "pelo chao passa pela passagem do pilar (menor y %.0f)" % r["min_y"])
	verifica.check(Game.partida.player_lives == 3 and Game.partida.current_collectibles == flores + 1, "e pega a vida e a flor do salao")


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase7"), "saida conclui vento forte")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
