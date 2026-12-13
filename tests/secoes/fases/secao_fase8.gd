class_name SecaoFase8
extends RefCounted
## Fase 9 do jogo (id fase8): o poco alto, o Rei que provoca e a porta do topo.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var espera_chefe: EsperaChefeTeste
var _rei_passagem: Node2D
var _portao: Node2D  # a porta trancada do topo (porta.gd)


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	espera_chefe = contexto.espera_chefe


func rodar() -> void:
	await _andar_a()
	await _andar_b()
	await _andar_c()
	await _andar_d()
	await _rei_provoca()
	await _chave2_e_portao()
	await _musica_tensa()
	_porta_do_topo()
	await _portao_abre()


## Corrente de ar: o pato boia ate o andar de cima e sai para o lado (lado = tecla).
func _sobe_na_corrente(x: float, y: float, lado: Key) -> void:
	mundo.reset_player(Vector2(x, y))
	await comandos.frames(150)
	await comandos.hold(lado, 30)
	await comandos.frames(40)


func _andar_a() -> void:
	print("-- fase 9 (o poco alto redesenhado: quatro andares e o portao do topo)")
	verifica.check(Game.estado.current_level_name == "fase8" and Game.partida.total_collectibles == 6, "fase 9 carregada com 6 flores")
	verifica.check(Game.sala.room_height == 1152 and Game.sala.room_width == 768, "o poco alto e uma sala alta (768x1152)")
	var pedras := arvore.get_nodes_in_group("plataforma_cai")
	verifica.check(pedras.size() == 8 and pedras.all(func(p): return p.tiles_w == 3),
		"pedras que caem sempre de 3 blocos (%d pedras)" % pedras.size())
	mundo.park_birds()
	await comandos.frames(5)
	mundo.reset_player(Vector2(56, 1088))
	await percurso.run_and_hop(KEY_RIGHT, 220, 440.0)
	verifica.check(Game.partida.keys == 1 and mundo.player().position.y == 1088.0, "andar A: chave 1 (x=%.0f)" % mundo.player().position.x)
	await comandos.hold(KEY_RIGHT, 80)
	verifica.check(mundo.node("Mecanicas/Porta1").is_open, "chave 1 abre a porta 1")
	await _sobe_na_corrente(728.0, 1088.0, KEY_LEFT)
	verifica.check(mundo.player().position.y == 864.0, "corrente A leva ao andar B (%s)" % mundo.player().position)


func _andar_b() -> void:
	mundo.set_gust("Mecanicas/Rajada1", false)
	mundo.reset_player(Vector2(648, 864))
	await percurso.run_and_hop(KEY_LEFT, 260, 200.0, 4.0)
	verifica.check(mundo.player().position.x < 240.0 and mundo.player().position.y == 864.0,
		"andar B: ponte de 3 pedras na calmaria (%s)" % mundo.player().position)
	await _sobe_na_corrente(40.0, 864.0, KEY_RIGHT)
	verifica.check(mundo.player().position.y == 640.0, "corrente B leva ao andar C (%s)" % mundo.player().position)


func _andar_c() -> void:
	var flores := Game.partida.current_collectibles
	mundo.reset_player(Vector2(150, 640))
	await percurso.hop_to(208.0, 592.0, 90)
	verifica.check(mundo.player().position.y == 592.0 and Game.partida.current_collectibles == flores + 1,
		"andar C: pulo duplo no pilar alto pega a flor (%s)" % mundo.player().position)
	mundo.reset_player(Vector2(360, 640))
	await percurso.run_and_hop(KEY_RIGHT, 120, 520.0)
	verifica.check(mundo.player().position.x >= 520.0 and mundo.player().position.y == 640.0,
		"andar C: pula o buraco (%s)" % mundo.player().position)
	await _sobe_na_corrente(728.0, 640.0, KEY_LEFT)
	verifica.check(mundo.player().position.y == 416.0, "corrente C leva ao andar D (%s)" % mundo.player().position)


func _andar_d() -> void:
	mundo.reset_player(Vector2(648, 416))
	await percurso.run_and_hop(KEY_LEFT, 220, 300.0, 4.0)
	verifica.check(mundo.player().position.x < 310.0 and mundo.player().position.y == 416.0,
		"andar D: pedras sobre o vao (%s)" % mundo.player().position)


func _rei_provoca() -> void:
	print("-- o Rei passa e provoca (climax)")
	_rei_passagem = mundo.node("Entidades/ReiPassagem")
	verifica.check(_rei_passagem.estado == "espera" and not Game.audio.musica_tensa_ligada, "antes do alto o Rei espera e a musica e a normal")
	await _sobe_na_corrente(40.0, 416.0, KEY_RIGHT)
	verifica.check(mundo.player().position.y == 192.0, "corrente D leva ao alto (%s)" % mundo.player().position)
	for i in 60:
		if _rei_passagem.estado != "espera":
			break
		await comandos.frames(1)
	verifica.check(_rei_passagem.estado != "espera" and Game.audio.musica_tensa_ligada and mundo.player().corpo.player_state == "auto",
		"pisou no alto: musica tensa, o pato para e o Rei vem (%s)" % _rei_passagem.estado)
	for i in 200:
		if _rei_passagem.estado == "fala":
			break
		await comandos.frames(1)
	verifica.check(_rei_passagem.estado == "fala" and _rei_passagem.visible and Game.legendas.atual().get("texto", "").begins_with("REI GAVIÃO"),
		"o Rei para no alto da sala e provoca o pato")
	verifica.check(await espera_chefe.falas_ate(func(): return _rei_passagem.estado == "fim", 400), "depois da fala ele some para o alto")
	await comandos.frames(5)
	verifica.check(mundo.player().corpo.player_state == "alive" and not _rei_passagem.visible, "o pato volta a obedecer")


func _chave2_e_portao() -> void:
	print("-- chave 2 e a porta do topo (sem rota por fora)")
	_portao = mundo.node("Mecanicas/PortaTopo")
	mundo.reset_player(Vector2(152, 192))
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1, "chave 2 no alto, antes do portao")
	var snap := Solids.snapshot(arvore)
	var parede := true
	for y in range(8, 128, 8):
		parede = parede and Solids.hits(snap, Rect2(_portao.position.x - 2.0, y, 4, 4))
	verifica.check(parede and _portao.is_in_group("solid") and _portao.get_rect().has_area(),
		"a porta trancada e solida e a parede vai ate o teto: nao ha rota por cima")
	mundo.reset_player(Vector2(180, 192))
	await percurso.run_and_hop(KEY_RIGHT, 230, 572.0, 4.0)  # (pula na beirada: com a pausa no pico o pulo vai mais longe)
	verifica.check(mundo.player().position.x > 560.0 and mundo.player().position.y == 192.0, "alto: 3 pedras sobre o vao ate o portao (%s)" % mundo.player().position)
	Game.partida.keys = 0
	mundo.reset_player(_portao.position + Vector2(-40, 0))
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(not _portao.is_open and mundo.player().position.x < _portao.position.x
		and Game.legendas.atual().get("texto", "").contains("TRANCADA"), "sem chave a porta nao abre (e avisa)")
	Game.legendas.pular_todas()


func _musica_tensa() -> void:
	print("-- musica tensa volta ao normal no dano")
	for i in 300:
		if Game.audio.musica_tensa_ligada:
			break
		await comandos.frames(1)
	verifica.check(Game.audio.musica_tensa_ligada, "no alto com o portao fechado a musica fica tensa")
	mundo.player().dano.reaparecer(true)
	await comandos.frames(3)
	verifica.check(not Game.audio.musica_tensa_ligada and _rei_passagem._calma > 0, "levou dano/morreu: a musica volta ao normal")
	mundo.reset_player(Vector2(600, 192))


func _porta_do_topo() -> void:
	print("-- porta do topo: a porta trancada comum, de frente na passagem (sem placa de saida visivel)")
	var saida9: Node2D = mundo.node("Itens/Saida")
	verifica.check(saida9.invisivel and not saida9.is_in_group("luz") and saida9.is_in_group("exit")
		and saida9.position.x > _portao.position.x + 16.0,
		"a placa de saida da fase 9 fica escondida logo depois da porta")
	verifica.check(_portao.trancada and _portao.tiles_h == 3 and arvore.current_scene.get_node_or_null("Mecanicas/PortaoTopo") == null
		and arvore.current_scene.get_node_or_null("FundoPortao") == null, "a porta do topo e a mesma porta trancada das outras fases")
	verifica.check(is_equal_approx(mundo.node("Mecanicas/Rajada1").forca, 0.5), "fase 9: rajada fraca (0,5) na ponte do andar B")


func _portao_abre() -> void:
	print("-- com a chave a porta abre e a fase termina logo depois dela")
	Game.partida.keys = 1
	mundo.reset_player(_portao.position + Vector2(-40, 0))
	var abriu := false
	comandos.key_event(KEY_RIGHT, true)
	for i in 600:
		await comandos.frames(1)
		abriu = abriu or _portao.is_open
		if Game.estado.game_state == "complete":
			break
	comandos.key_event(KEY_RIGHT, false)
	verifica.check(abriu, "a chave destranca e a porta abre")
	verifica.check(Game.partida.keys == 0 and not Game.audio.musica_tensa_ligada, "a chave foi usada e a musica voltou ao normal")
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase8"), "o pato atravessa a porta e a fase 9 termina")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 9 leva a fase final")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
