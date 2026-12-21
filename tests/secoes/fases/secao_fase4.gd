class_name SecaoFase4
extends RefCounted
## Fase 5 do jogo (id fase4): o corredor do rei (escadas, chave, placa, saida pela placa). Os trechos
## novos (segunda chave, estantes, lustres e grades) ficam em SecaoFase4Corredor.

const Solids := preload("res://scripts/nucleo/solids.gd")
const TERREO_Y := 544.0  # corredor_longo.py: F = 34
const PLATAFORMA_Y := 496.0  # 3 blocos acima

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _corredor: SecaoFase4Corredor


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre
	_corredor = SecaoFase4Corredor.new(contexto)


## Pena dourada secreta (ideias extras de 2026-12-13): escondida atras de uma ParedeFalsa (celulas
## tiradas da camada solida no jogo: sem colisao, desbota com o pato dentro); pegar grava no save.
func _pena_dourada() -> void:
	print("-- pena dourada atras da parede falsa")
	var pena: Node2D = arvore.current_scene.get_node_or_null("Itens/PenaDourada")
	var falsa := arvore.current_scene.find_child("ParedeFalsa", true, false) as ParedeFalsa
	var snap = load("res://scripts/nucleo/solids.gd").snapshot(arvore)
	verifica.check(pena != null and falsa != null and falsa.area().grow(1.0).has_point(pena.position + Vector2(0, -1))
		and not load("res://scripts/nucleo/solids.gd").hits(snap, falsa.area().grow(-2.0)),
		"a pena dourada fica escondida atras da parede falsa (sem colisao)")
	if pena == null or falsa == null:
		return
	Game.progresso.penas.erase("fase4")
	mundo.reset_player(pena.position)
	await comandos.frames(12)
	verifica.check(falsa.modulate.a < 1.0, "com o pato dentro, a parede falsa desbota")
	verifica.check(Game.progresso.tem_pena("fase4") and not is_instance_valid(pena), "o pato atravessa e pega a pena (fica no save)")
	Game.legendas.pular_todas()


func rodar() -> void:
	await _chegada_e_gaviaozinho()
	_do_brejo_a_torre()
	await _escadas()
	await _chave_e_porta()
	await _corredor.rodar()
	await _caixa_na_placa()
	await _pena_dourada()  # (depois da chegada: o teste move o pato)
	await _saida_pela_placa()
	await _proxima_fase()


func _chegada_e_gaviaozinho() -> void:
	print("-- fase 5: o corredor do rei (escadas, chave, placa, saida pela placa)")
	verifica.check(Game.estado.current_level_name == "fase4" and Game.partida.total_collectibles == 6, "corredor do rei carregado com 6 flores")
	verifica.check(arvore.current_scene.get_node_or_null("PortalChegada") == null and arvore.current_scene.entrada_andando,
		"sem portal de chegada: o pato entra andando pela borda")
	await torre.confere_chegada(Vector2(72, TERREO_Y))
	await _gaviaozinho(mundo.node("Entidades/Gaviaozinho1"), PLATAFORMA_Y)
	mundo.parar_inimigos()


func _do_brejo_a_torre() -> void:
	print("-- fase 5: o comeco e a passagem do brejo para a entrada da torre")
	var brejo4: TileMapLayer = mundo.node("TerrenoBrejo")
	var col_max := -1
	var col_min := 999
	for c in brejo4.get_used_cells():
		col_max = maxi(col_max, c.x)
		col_min = mini(col_min, c.x)
	verifica.check(brejo4.tile_set.resource_path.ends_with("brejo_solida.tres") and col_min == 0
		and col_max * 16 < 400, "o corredor comeca na lama do brejo, so ate a entrada da torre (ate x=%d)" % (col_max * 16 + 16))
	verifica.check(mundo.node("Fundo").tema_de_fora == TemasFundo.Tema.BREJO_FUNDO and mundo.node("Fundo").fora_ate > 200.0,
		"a paisagem do comeco ainda e a do brejo (a parede da torre comeca na fachada)")


func _escadas() -> void:
	var p := mundo.player()
	print("-- escadas (blocos diagonais)")
	mundo.reset_player(Vector2(552, TERREO_Y))
	Input.action_press("right")
	var no_ar := 0
	for i in 70:
		await comandos.frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			no_ar += 1
	Input.action_release("right")
	verifica.check(p.position.y == PLATAFORMA_Y and no_ar == 0, "escada: sobe 3 blocos andando, sem sair do chao (%s, %d no ar)" % [p.position, no_ar])
	mundo.reset_player(Vector2(772, PLATAFORMA_Y))
	Input.action_press("right")
	no_ar = 0
	for i in 70:
		await comandos.frames(1)
		if not p.colisao.place_meeting(p.position.x, p.position.y + 1.0):
			no_ar += 1
	Input.action_release("right")
	verifica.check(p.position.y == TERREO_Y and no_ar == 0, "e desce do outro lado sem cair (%s, %d no ar)" % [p.position, no_ar])


func _chave_e_porta() -> void:
	print("-- chave e porta trancada")
	var porta: Node2D = mundo.node("Mecanicas/Porta1")
	verifica.check(Game.partida.keys == 0 and porta.trancada and not porta.is_open, "comeca sem chave e com a porta trancada")
	mundo.reset_player(Vector2(984, PLATAFORMA_Y))
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1, "pega a chave no ressalto")
	mundo.reset_player(Vector2(1042, TERREO_Y))
	Input.action_press("right")
	await comandos.frames(30)
	Input.action_release("right")
	await comandos.frames(30)
	verifica.check(porta.is_open and Game.partida.keys == 0, "a chave abre a porta trancada")


func _caixa_na_placa() -> void:
	print("-- caixa na placa")
	var porta_placa: Node2D = mundo.node("Mecanicas/PortaPlaca")
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	verifica.check(not porta_placa.is_open, "porta da placa fechada")
	caixa.position = Vector2(6088, TERREO_Y)
	await comandos.frames(40)
	verifica.check(porta_placa.is_open, "a caixa na placa segura a porta aberta")


func _saida_pela_placa() -> void:
	var p := mundo.player()
	print("-- fim da fase: a placa com seta")
	var ex: Node2D = mundo.node("Itens/Saida")
	verifica.check(ex.sentido() == 1 and ex.is_in_group("luz") and ex.luzes().size() == 1,
		"a saida e a placa com seta para a direita, com luz propria")
	mundo.reset_player(ex.position + Vector2(-24, 0))
	Input.action_press("right")
	for i in 30:
		await comandos.frames(1)
		if p.corpo.player_state == "saindo":
			break
	Input.action_release("right")
	await comandos.frames(1)
	var t_saida := Game.partida.level_elapsed_seconds
	verifica.check(p.corpo.player_state == "saindo" and Game.partida.saindo, "passou da placa: o pato para de obedecer e segue sozinho")
	var x_saida := p.position.x
	var x_ant := x_saida
	var nunca_volta := true
	Input.action_press("left")
	for i in 30:
		await comandos.frames(1)
		nunca_volta = nunca_volta and p.position.x >= x_ant
		x_ant = p.position.x
	Input.action_release("left")
	verifica.check(nunca_volta and p.position.x > x_saida + 10.0,
		"segurar ESQUERDA nao faz ele voltar: segue andando (x %.0f -> %.0f)" % [x_saida, p.position.x])
	var quadros_saida := 30
	for i in 400:
		await comandos.frames(1)
		quadros_saida += 1
		if Game.estado.game_state == "complete":
			break
	verifica.check(quadros_saida >= CaminhadaPato.SAIDA_MIN and quadros_saida <= CaminhadaPato.SAIDA_MAX + 5,
		"a saida dura entre SAIDA_MIN e SAIDA_MAX quadros (%d)" % quadros_saida)
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase4"), "ele sai da tela e a fase termina")
	verifica.check(absf(Game.partida.level_elapsed_seconds - t_saida) < 0.05, "o relogio da fase para durante a caminhada")


func _proxima_fase() -> void:
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "corredor leva a sala do trono")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()


## Gaviaozinho novo: patrulha baixa (altura_voo acima do chao reto) e lenta, demora a avistar o
## pato e, avistou, a investida inteira (preparo, investida, recuperacao: cada parte com pelo
## menos 16 quadros de fisica) sem nunca entrar em solido; depois volta para a patrulha.
func _gaviaozinho(gv: Node2D, chao: float) -> void:
	print("-- gaviaozinho: voa baixo e devagar, demora a avistar, investida inteira")
	for e in arvore.get_nodes_in_group("enemy"):
		if e != gv:
			e.set_physics_process(false)
			e.position = Vector2(-500, -500)
	verifica.check(gv.corpo.cruise_y == chao - gv.altura_voo and gv.altura_voo == 20.0 and gv.velocidade < 0.5
		and gv.tempo_avistar >= 30, "patrulha baixa (y=%.0f, 20 px acima do chao) e lenta (%.2f px/quadro)" % [gv.corpo.cruise_y, gv.velocidade])
	verifica.check(load("res://scripts/nucleo/sprites.gd").has_art(DesenhoGaviaozinho.ARTE_ATAQUE), "arte nova do ataque (gaviaozinho_ataque.png)")
	Game.partida.debug_invincible = true
	gv.position = Vector2(gv.corpo.start_x, gv.corpo.cruise_y)
	gv.corpo.dir = 1
	gv.corpo.cooldown = 0
	gv.corpo.avistar = 0.0
	gv.corpo.state = "voo"
	mundo.reset_player(Vector2(gv.corpo.start_x + 40.0, chao))
	var ate_avistar := -1
	for i in 120:
		await comandos.frames(1)
		if gv.corpo.state != "voo":
			ate_avistar = i + 1
			break
	verifica.check(ate_avistar >= gv.tempo_avistar and ate_avistar <= gv.tempo_avistar + 10,
		"so avista o pato depois de olhar um tempo (%d quadros)" % ate_avistar)
	var dur := {}
	var em_solido := 0
	for i in 600:
		await comandos.frames(1)
		dur[gv.corpo.state] = int(dur.get(gv.corpo.state, 0)) + 1
		if Solids.hits(Solids.snapshot(arvore), gv.get_mask()):
			em_solido += 1
		if gv.corpo.state == "voo":
			break
	Game.partida.debug_invincible = false
	verifica.check(int(dur.get("preparo", 0)) + 1 >= 16 and int(dur.get("investida", 0)) >= 16 and int(dur.get("recuperacao", 0)) >= 16,
		"avistou: investida na hora com a animacao inteira (%s)" % [dur])
	verifica.check(gv.corpo.state == "voo" and em_solido == 0, "e volta para a patrulha sem entrar em parede (%d quadros dentro)" % em_solido)
