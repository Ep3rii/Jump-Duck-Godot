class_name SecaoFase6
extends RefCounted
## Fase 7 do jogo (id fase6): a escadaria (escadas vai-e-volta de degraus finos). Aqui o pe da
## torre; os contrapesos, o relogio e o campanario (2026-12-21) ficam em SecaoFase6Subida.

const Solids := preload("res://scripts/nucleo/solids.gd")
const CaixaScene := preload("res://scenes/caixa.tscn")
## Quanto a base da escadaria desceu (escadaria_longa.py, ANTIGA = 156 linhas).
const Y0 := 2496.0

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var torre: ConferenciaTorreTeste
var _z_inicial: int
var _subida: SecaoFase6Subida


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	torre = contexto.torre
	_subida = SecaoFase6Subida.new(contexto)


func rodar() -> void:
	_escadaria_carregada()
	await _chegada()
	await _chao_livre()
	await _sobe_lance_fino()
	await _vira_no_patamar()
	await _baixo_pulo_nos_degraus()
	await _caixas_e_degraus_finos()
	_aves_atravessam()
	await _pedra_que_cai()
	await _passarela()
	await _subida.rodar()
	await _saida()


func _escadaria_carregada() -> void:
	print("-- fase 7: a escadaria (escadas vai-e-volta de degraus finos)")
	verifica.check(Game.estado.current_level_name == "fase6" and Game.partida.total_collectibles == 6, "a escadaria carregada com 6 flores")
	var coruja := mundo.node("Dicas/Coruja")
	verifica.check(coruja != null and coruja.bicho == "coruja" and not "|".join(coruja.falas).contains("PULO"),
		"a coruja avisa das aves do Rei e nao ensina comando")
	verifica.check(mundo.node("Luz").ambiente().r < 0.66, "noite, mais escura")
	var fundo: TileMapLayer = mundo.node("EscadasFundo")
	verifica.check(fundo.z_index == -790 and fundo.is_in_group("solid_tiles")
		and arvore.current_scene.get_node_or_null("EscadasFrente") == null,
		"escadas vai-e-volta numa camada so, atras do pato (-790), sem lances cruzados")
	torre.confere_torre()
	var sujos := []
	for d: Array in (mundo.node("Ambiente") as Ambiente).detalhes.lista:
		sujos.append_array(_sujeira_em_degrau_fino(d, [fundo, mundo.node("Terreno")]))
	verifica.check(sujos.is_empty(), "sem musgo, entulho nem teia nos degraus finos (%d)" % sujos.size())
	torre.confere_decor_torre(20)


func _chegada() -> void:
	await torre.confere_chegada(Vector2(56, 1216 + Y0))
	mundo.park_birds()
	var p := mundo.player()
	_z_inicial = p.z_index


func _chao_livre() -> void:
	var p := mundo.player()
	print("-- chao livre embaixo das escadas")
	mundo.reset_player(Vector2(100, 1216 + Y0))
	var flores := Game.partida.current_collectibles
	var r := await percurso.andar_ate(KEY_RIGHT, func(): return p.position.x >= 400.0, 200)
	verifica.check(p.position.x >= 400.0 and r["min_y"] == 1216.0 + Y0, "anda pelo chao sem esbarrar em nada (menor y %.0f)" % r["min_y"])
	verifica.check(Game.partida.current_collectibles == flores + 1, "e pega a flor do chao")


func _sobe_lance_fino() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- subir um lance fino andando")
	mundo.reset_player(Vector2(200, 1216 + Y0))
	var r := await percurso.andar_ate(KEY_RIGHT, func(): return p.position.x >= 562.0, 200)
	verifica.check(p.position.y == 1136.0 + Y0 and r["no_ar"] == 0 and Game.partida.player_lives == vidas,
		"sobe o 1o lance ate o patamar sem sair do chao (%s, %d no ar)" % [p.position, r["no_ar"]])
	verifica.check(r["camadas"].keys() == ["EscadasFundo"] and not r["frente"] and p.z_index == _z_inicial,
		"uma camada so: o pato nunca passa para a frente da escada (camadas %s)" % [r["camadas"].keys()])


func _vira_no_patamar() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- virar no patamar e subir o lance de cima")
	mundo.reset_player(Vector2(600, 1136 + Y0))
	await comandos.hold(KEY_RIGHT, 20)
	var z_sempre := true
	comandos.key_event(KEY_LEFT, true)
	for i in 160:
		await comandos.frames(1)
		z_sempre = z_sempre and p.z_index == _z_inicial
		if p.position.y <= 1056.0 + Y0 and p.position.x <= 527.0:
			break
	comandos.key_event(KEY_LEFT, false)
	await arvore.process_frame
	await comandos.frames(2)
	verifica.check(p.position.y == 1056.0 + Y0 and Game.partida.player_lives == vidas and z_sempre,
		"vira no patamar e sobe o lance de cima, para a esquerda (%s)" % [p.position])
	mundo.reset_player(Vector2(562, 1136 + Y0))
	var r := await percurso.andar_ate(KEY_RIGHT, func(): return false, 30)
	verifica.check(r["min_y"] == 1136.0 + Y0 and p.position.y == 1136.0 + Y0,
		"andando no patamar ate a parede o pato nao sobe no lance de cima (menor y %.0f)" % r["min_y"])
	mundo.reset_player(Vector2(544, 1144 + Y0))  # de pe no 1o lance
	await comandos.frames(2)
	var y_pico := p.position.y
	var bateu := false
	comandos.key_event(KEY_SPACE, true)
	for i in 50:
		await comandos.frames(1)
		if i == 2:
			comandos.key_event(KEY_SPACE, false)
		y_pico = minf(y_pico, p.position.y)
		bateu = bateu or Solids.hits(Solids.snapshot(arvore), p.get_mask())
	comandos.key_event(KEY_SPACE, false)
	await comandos.frames(2)
	verifica.check(y_pico > 1064.0 + Y0 + 16.0 and p.position.y == 1144.0 + Y0 and not bateu,
		"pulando no lance o pato nao bate a cabeca no lance de cima (pico %.0f, y %.0f)" % [y_pico, p.position.y])


func _baixo_pulo_nos_degraus() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- BAIXO + PULO desce pelos degraus finos")
	mundo.reset_player(Vector2(568, 1060 + Y0))
	await comandos.frames(30)
	verifica.check(p.position.y == 1088.0 + Y0 and p.colisao.place_meeting(p.position.x, p.position.y + 1.0),
		"caindo de cima o pato pousa no degrau fino do 2o lance (y=%.0f)" % p.position.y)
	var ignora := await percurso.baixo_pulo(50)
	verifica.check(ignora > 0 and p.position.y == 1136.0 + Y0 and Game.partida.player_lives == vidas,
		"BAIXO + PULO no degrau desce ate o patamar de baixo (y=%.0f)" % p.position.y)
	mundo.reset_player(Vector2(568, 1136 + Y0))
	await comandos.frames(5)
	await percurso.baixo_pulo(60)
	verifica.check(p.position.y == 1216.0 + Y0 and Game.partida.player_lives == vidas, "e do patamar fino ao chao (80 px) sem dano (y=%.0f)" % p.position.y)
	comandos.key_event(KEY_DOWN, true)
	await comandos.press_key(KEY_SPACE)
	await comandos.frames(3)
	comandos.key_event(KEY_DOWN, false)
	verifica.check(p.position.y < 1216.0 + Y0, "no chao de pedra BAIXO + PULO e pulo normal")
	await comandos.frames(60)


func _caixas_e_degraus_finos() -> void:
	print("-- caixas e degraus finos")
	var box: Caixa = CaixaScene.instantiate()
	box.position = Vector2(568, 1106 + Y0)
	mundo.node("Itens").add_child(box)
	await comandos.frames(60)
	verifica.check(box.position.y == 1136.0 + Y0 and box.corpo.state == "idle", "caixa solta acima do patamar fino pousa nele (y=%.0f)" % box.position.y)
	box.position = Vector2(568, 1180 + Y0)
	box.corpo.state = "thrown"
	box.corpo.vel = Vector2(0, -6)
	var box_min: float = box.position.y
	for i in 90:
		await comandos.frames(1)
		box_min = minf(box_min, box.position.y)
		if box.corpo.state == "idle":
			break
	verifica.check(box_min > 1104.0 + Y0 and box_min < 1120.0 + Y0 and box.position.y == 1136.0 + Y0 and box.corpo.state == "idle",
		"caixa arremessada de baixo atravessa o patamar e pousa nele na volta (menor y %.0f)" % box_min)
	box.queue_free()
	await comandos.frames(1)


func _aves_atravessam() -> void:
	print("-- aves atravessam os degraus finos")
	var snap := Solids.snapshot(arvore)
	verifica.check(not Solids.hits(snap, Rect2(560, 1136 + Y0, 16, 8)) and Solids.line_clear(snap, Vector2(568, 1100 + Y0), Vector2(568, 1180 + Y0)),
		"Solids.hits e line_clear deixam passar pelo patamar fino")
	verifica.check(Solids.hits_pe(snap, Rect2(560, 1136 + Y0, 16, 1), 1136.0 + Y0), "quem pisa (hits_pe) encontra o patamar")


func _pedra_que_cai() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- pedra que cai no patamar")
	var pedra: Node2D = mundo.node("Mecanicas/Pedra1")
	mundo.reset_player(Vector2(592, 976 + Y0))
	await comandos.frames(5)
	verifica.check(pedra.state == "tremendo" and pedra.is_in_group("solid"), "pisou: a pedra treme e ainda segura")
	await comandos.frames(30)
	verifica.check(pedra.state == "caindo" and not pedra.is_in_group("solid"), "depois de meio segundo ela cai")
	await comandos.frames(60)
	verifica.check(p.position.y >= 1100.0 + Y0 and p.position.y <= 1124.0 + Y0 and Game.partida.player_lives == vidas - 1,
		"o pato cai no 2o lance e a queda alta machuca (y=%.0f)" % p.position.y)
	await comandos.frames(120)
	verifica.check(pedra.state != "caindo" and pedra.is_in_group("solid"), "a pedra volta para o lugar")


func _passarela() -> void:
	var vidas := Game.partida.max_lives
	var p := mundo.player()
	print("-- passarela com pedras sobre o vao")
	mundo.reset_player(Vector2(424, 896 + Y0))
	await percurso.run_and_hop(KEY_LEFT, 140, 200.0)
	verifica.check(p.position.x <= 200.0 and p.position.y == 896.0 + Y0 and Game.partida.player_lives == vidas,
		"pedras que caem atravessam o vao da passarela (%s)" % [p.position])


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase6"), "saida conclui a escadaria")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()


## O detalhe do ambiente 'd' repetido uma vez por camada em que ele cai num degrau fino.
func _sujeira_em_degrau_fino(d: Array, camadas: Array) -> Array:
	var achados := []
	var pd: Vector2 = d[0]
	var cel := Vector2i(floori(pd.x / 16.0), floori((pd.y + 8.0) / 16.0))
	if str(d[1]) in ["teia", "musgo_pendurado"]:
		cel.y = floori((pd.y - 8.0) / 16.0)
	for l: TileMapLayer in camadas:
		if _degrau_fino(l, cel):
			achados.append(d)
	return achados


func _degrau_fino(camada: TileMapLayer, cel: Vector2i) -> bool:
	var td := camada.get_cell_tile_data(cel)
	return td != null and td.get_custom_data("fino")
