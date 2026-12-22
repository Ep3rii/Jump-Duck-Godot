class_name SecaoFase8
extends RefCounted
## Fase 9 do jogo (id fase8): o poco alto refeito (proposta aprovada em 2026-12-22). Aqui a carga, o fundo
## seco, o Rei que provoca e a porta do topo; a agua e os mecanismos ficam em SecaoFase8Agua.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var espera_chefe: EsperaChefeTeste
var _agua: SecaoFase8Agua
var _rei_passagem: Node2D
var _portao: Node2D  # a porta trancada do topo (porta.gd)


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	espera_chefe = contexto.espera_chefe
	_agua = SecaoFase8Agua.new(contexto)


func rodar() -> void:
	_carga()
	await _fundo_seco()
	await _agua.rodar()
	await _rei_provoca()
	await _chave2_e_portao()
	await _musica_tensa()
	_porta_do_topo()
	await _portao_abre()


func _carga() -> void:
	print("-- fase 9 (o poco alto refeito: a agua leva o pato para cima)")
	verifica.check(Game.estado.current_level_name == "fase8" and Game.partida.total_collectibles == 9, "fase 9 carregada com 9 flores")
	verifica.check(Game.sala.room_height == 2944 and Game.sala.room_width == 960, "o poco alto e uma sala alta (960x2944)")
	verifica.check(arvore.get_nodes_in_group("ave").size() == 8 and arvore.get_nodes_in_group("aguia").is_empty(),
		"5 gavioezinhos e 3 corvos, sem aguia (%d aves)" % arvore.get_nodes_in_group("ave").size())
	verifica.check(arvore.current_scene.find_children("*", "AreaVento", true, false).is_empty(), "nenhum vento: a fase 8 ja e dele")
	verifica.check((mundo.node("Fundo") as FundoFase).luz_ambiente() == FundoFase.LUZ_FUNDO_DO_POCO, "o fundo do poco e penumbra")


func _fundo_seco() -> void:
	print("-- o fundo seco: a chave e a casa do registro")
	mundo.reset_player(Vector2(904, 2592))
	await comandos.frames(5)
	verifica.check(Game.partida.keys == 1, "a chave fica no fim da galeria da direita")
	mundo.reset_player(Vector2(660, 2848))
	await comandos.hold(KEY_RIGHT, 40)
	await comandos.frames(30)
	verifica.check(mundo.node("Mecanicas/Porta1").is_open and Game.partida.keys == 0, "e abre a casa do registro")


func _rei_provoca() -> void:
	print("-- o Rei passa e provoca (climax)")
	_rei_passagem = mundo.node("Entidades/ReiPassagem")
	verifica.check(_rei_passagem.estado == "espera" and not Game.audio.musica_tensa_ligada, "antes do alto o Rei espera e a musica e a normal")
	mundo.reset_player(Vector2(300, 224))
	await percurso.hop_to(264.0, 192.0, 90)
	verifica.check(mundo.player().position.y == 192.0, "da boca do poco o pato pula para a sala do portao (%s)" % mundo.player().position)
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
	print("-- a porta grande do topo (sem rota por fora)")
	_portao = mundo.node("Mecanicas/PortaTopo")
	verifica.check(arvore.get_nodes_in_group("chave").filter(func(c): return c.position.y < 300.0).is_empty(),
		"sem chave comum no alto: a porta grande abre com a chave dourada do Rei")
	var snap := Solids.snapshot(arvore)
	var parede := true
	for y in range(8, 128, 8):
		parede = parede and Solids.hits(snap, Rect2(_portao.position.x - 2.0, y, 4, 4))
	verifica.check(parede and _portao.is_in_group("solid") and _portao.get_rect().has_area(),
		"a porta grande e solida e a parede vai ate o teto: nao ha rota por cima")
	mundo.reset_player(Vector2(250, 192))
	await percurso.run_and_hop(KEY_RIGHT, 260, 660.0, 4.0)  # (pula na beirada: com a pausa no pico o pulo vai mais longe)
	verifica.check(mundo.player().position.x > 640.0 and mundo.player().position.y == 192.0, "alto: 3 pedras sobre o vao ate o portao (%s)" % mundo.player().position)
	Game.progresso.chave_rei = false
	mundo.reset_player(_portao.position + Vector2(-40, 0))
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(not _portao.aberta() and mundo.player().position.x < _portao.position.x
		and Game.legendas.atual().get("texto", "").contains("CHAVE DOURADA"),
		"sem a chave dourada a porta nao abre (e avisa)")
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
	mundo.reset_player(Vector2(700, 192))


func _porta_do_topo() -> void:
	print("-- porta do topo: a porta grande da chave dourada (sem placa de saida visivel)")
	var saida9: Node2D = mundo.node("Itens/Saida")
	verifica.check(saida9.invisivel and not saida9.is_in_group("luz") and saida9.is_in_group("exit")
		and saida9.position.x > _portao.position.x + 16.0,
		"a placa de saida da fase 9 fica escondida logo depois da porta")
	verifica.check(_portao.is_in_group("porta_trono") and arvore.current_scene.get_node_or_null("Mecanicas/PortaoTopo") == null,
		"pedido 2026-12-13: o fim da fase 9 e a porta grande (porta_trono.gd)")


func _portao_abre() -> void:
	print("-- com a chave dourada a porta abre e a fase termina logo depois dela")
	Game.progresso.chave_rei = true
	mundo.reset_player(_portao.position + Vector2(-40, 0))
	var abriu := false
	comandos.key_event(KEY_RIGHT, true)
	for i in 600:
		await comandos.frames(1)
		abriu = abriu or _portao.estado != "fechada"
		if Game.estado.game_state == "complete":
			break
	comandos.key_event(KEY_RIGHT, false)
	verifica.check(abriu, "a chave dourada abre a porta grande")
	verifica.check(not Game.audio.musica_tensa_ligada, "porta aberta: a musica voltou ao normal")
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase8"), "o pato atravessa a porta e a fase 9 termina")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 9 leva a fase final")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
