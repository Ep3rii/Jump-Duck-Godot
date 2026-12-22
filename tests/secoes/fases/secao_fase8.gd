class_name SecaoFase8
extends RefCounted
## Fase 9 do jogo (id fase8): o poco alto refeito (proposta aprovada em 2026-12-22). Aqui a carga, o fundo
## seco, o Rei que provoca e a saida; a agua e os mecanismos ficam em SecaoFase8Agua.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var espera_chefe: EsperaChefeTeste
var _agua: SecaoFase8Agua
var _rei_passagem: Node2D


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
	await _travessia_do_alto()
	await _musica_tensa()
	await _portao_trancado()
	await _chave_do_portao()
	await _portao_abre_e_termina()


func _carga() -> void:
	print("-- fase 9 (o poco alto refeito: a agua leva o pato para cima)")
	verifica.check(Game.estado.current_level_name == "fase8" and Game.partida.total_collectibles == 9, "fase 9 carregada com 9 flores")
	verifica.check(Game.sala.room_height == 2944 and Game.sala.room_width == 960, "o poco alto e uma sala alta (960x2944)")
	verifica.check(arvore.get_nodes_in_group("ave").size() == 8,
		"5 gavioezinhos e 3 corvos (%d aves)" % arvore.get_nodes_in_group("ave").size())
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


func _travessia_do_alto() -> void:
	print("-- o alto do poco: as pedras e a passagem livre")
	mundo.reset_player(Vector2(250, 192))
	await percurso.run_and_hop(KEY_RIGHT, 260, 660.0, 4.0)  # (pula na beirada: com a pausa no pico o pulo vai mais longe)
	verifica.check(mundo.player().position.x > 640.0 and mundo.player().position.y == 192.0, "alto: 3 pedras sobre o vao ate o tapete (%s)" % mundo.player().position)


func _musica_tensa() -> void:
	print("-- musica tensa volta ao normal no dano")
	for i in 300:
		if Game.audio.musica_tensa_ligada:
			break
		await comandos.frames(1)
	verifica.check(Game.audio.musica_tensa_ligada, "no alto, depois do Rei, a musica fica tensa")
	mundo.player().dano.reaparecer(true)
	await comandos.frames(3)
	verifica.check(not Game.audio.musica_tensa_ligada and _rei_passagem._calma > 0, "levou dano/morreu: a musica volta ao normal")
	mundo.reset_player(Vector2(700, 192))


## Pedido 2026-12-22: no lugar da porta grande, um portao de ferro que abre com a chave comum.
func _portao_trancado() -> void:
	print("-- o portao de ferro: de perfil, maior que as portas, trancado")
	var portao: PortaoDeFerro = mundo.node("Mecanicas/PortaoDeFerro")
	verifica.check(portao.get_rect().size == Vector2(16, 64) and portao.is_in_group("solid"), "a grade de perfil fecha a passagem de 4 blocos")
	verifica.check(Solids.hits(Solids.snapshot(arvore), Rect2(864, 32, 8, 8)) and Solids.hits(Solids.snapshot(arvore), Rect2(864, 120, 48, 6)),
		"a torre vai do teto ate a passagem")
	Game.progresso.chave_rei = true
	mundo.reset_player(Vector2(830, 192))
	await comandos.hold(KEY_RIGHT, 60)
	verifica.check(portao.estado == PortaoDeFerro.Estado.TRANCADO and mundo.player().position.x < 880.0, "sem a chave comum ele nao abre, nem com a dourada")
	Game.progresso.chave_rei = false


func _chave_do_portao() -> void:
	print("-- a chave do portao fica na mesma sala, dois pulos acima da margem")
	mundo.reset_player(Vector2(264, 192))
	await percurso.hop_to(184.0, 144.0, 90)
	verifica.check(mundo.player().position.y == 144.0, "da margem a primeira prateleira (%s)" % mundo.player().position)
	await percurso.hop_to(110.0, 96.0, 90)
	await comandos.frames(5)
	verifica.check(Game.partida.keys == 1, "e dela a chave (%s)" % mundo.player().position)


func _portao_abre_e_termina() -> void:
	print("-- com a chave: o cadeado cai, a grade sobe e a fase termina")
	var portao: PortaoDeFerro = mundo.node("Mecanicas/PortaoDeFerro")
	mundo.reset_player(Vector2(800, 192))
	var segurou := true
	var calma_antes_da_saida := false
	comandos.key_event(KEY_RIGHT, true)
	for i in 400:
		await comandos.frames(1)
		if portao.estado != PortaoDeFerro.Estado.ABERTO:
			segurou = segurou and mundo.player().position.x < 880.0
		if Game.estado.game_state == "complete":
			break
		calma_antes_da_saida = not Game.audio.musica_tensa_ligada
	comandos.key_event(KEY_RIGHT, false)
	verifica.check(portao.estado == PortaoDeFerro.Estado.ABERTO and Game.partida.keys == 0, "a chave e gasta e o portao fica aberto")
	verifica.check(segurou, "enquanto a grade sobe ninguem passa por baixo")
	verifica.check(calma_antes_da_saida, "no tapete da saida a musica volta ao normal")
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase8"), "o pato atravessa a passagem e a fase 9 termina")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 9 leva a fase final")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
