class_name SecaoFase4Corredor
extends RefCounted
## Fase 5 do jogo (id fase4), alongada em 2026-12-21: a segunda chave no porao, as estantes sobre trilhos
## (ficam onde o pato deixou, decisao do dono), as caixas empilhadas, os lustres (so plataformas) com a
## alavanca, a grade que segura 4 s e a caixa que cai do andar de cima na placa.

const T := 16.0
const TERREO_Y := 34 * T
const PRIMEIRO_Y := 26 * T
const SEGUNDO_Y := 18 * T
const SOTAO_Y := 10 * T
const PRATELEIRA_ALTA_Y := 13 * T
const ALTO_DOS_LUSTRES_Y := 25 * T
const QUADROS_DA_GRADE := 240  # decisao do dono: 4 s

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
	_trechos()
	mundo.parar_inimigos()
	await _segunda_chave()
	await _estante_desliza_e_fica()
	await _estante_abre_a_passagem()
	await _estante_vira_ponte()
	await _caixas_empilhadas()
	await _lustre_leva_o_pato()
	await _alavanca_abre_a_grade()
	await _grade_segura_quatro_segundos()
	await _caixa_cai_na_placa()


func _trechos() -> void:
	print("-- fase 5: o corredor longo em quatro trechos")
	verifica.check(Game.sala.room_width == 6400, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 8, "oito checkpoints")
	var vidas := arvore.current_scene.find_children("Vida*", "", true, false)
	verifica.check(vidas.size() == 3, "tres vidas (%d)" % vidas.size())
	var inimigos := arvore.get_nodes_in_group("enemy")
	var aguias := inimigos.filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(aguias.is_empty() and inimigos.size() == 9, "nove gavioezinhos e nenhuma aguia (%d inimigos)" % inimigos.size())
	verifica.check(arvore.current_scene.find_children("Lustre*", "Node2D", true, false).size() == 10, "dez lustres: cinco de ida e cinco de volta")


func _segunda_chave() -> void:
	print("-- fase 5: a segunda chave fica no fundo do porao")
	var porta: Node2D = mundo.node("Mecanicas/Porta2")
	var chave: Node2D = mundo.node("Itens/Chave2")
	verifica.check(porta.trancada and chave.position.y > TERREO_Y + 100.0, "embaixo do corredor, e a segunda porta trancada")
	Game.partida.keys = 0
	mundo.reset_player(chave.position)
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1, "pega a chave do porao")
	mundo.reset_player(Vector2(porta.position.x - 24.0, TERREO_Y))
	Input.action_press("right")
	await comandos.frames(30)
	Input.action_release("right")
	await comandos.frames(30)
	verifica.check(porta.is_open and Game.partida.keys == 0, "ela abre a porta da biblioteca")


## Decisao do dono (2026-12-21): a estante fica onde o pato a deixou, e da para empurrar dos dois lados.
func _estante_desliza_e_fica() -> void:
	print("-- fase 5: a estante desliza no trilho e fica onde foi deixada")
	var estante: EstanteDeslizante = mundo.node("Mecanicas/EstanteDegrau")
	var x0 := estante.position.x
	mundo.reset_player(Vector2(x0 - 24.0, TERREO_Y))
	await comandos.hold(KEY_RIGHT, 80)
	var x1 := estante.position.x
	verifica.check(x1 > x0 + 40.0, "andando contra ela, o pato a empurra (%.0f px)" % (x1 - x0))
	mundo.reset_player(Vector2(1700, TERREO_Y))
	await comandos.frames(120)
	verifica.check(estante.position.x == x1, "longe dele, ela fica")
	mundo.reset_player(Vector2(x1 + EstanteDeslizante.LADO + 24.0, TERREO_Y))
	await comandos.hold(KEY_LEFT, 60)
	verifica.check(estante.position.x < x1 - 20.0, "e do outro lado ele a empurra de volta")
	mundo.reset_player(Vector2(estante.position.x + 24.0, TERREO_Y - EstanteDeslizante.LADO))
	await comandos.hold(KEY_RIGHT, 10)
	verifica.check(mundo.player().position.y == TERREO_Y - EstanteDeslizante.LADO, "da para andar em cima dela")
	estante.position.x = estante.trilho.y - 32.0
	mundo.reset_player(Vector2(estante.position.x + 24.0, TERREO_Y - EstanteDeslizante.LADO))
	await comandos.frames(3)
	await comandos.play(80, [], {2: KEY_SPACE, 18: KEY_SPACE})
	verifica.check(mundo.player().position.y == TERREO_Y - 6.0 * T, "de cima dela alcanca o apoio do andar seguinte (y=%.0f)" % mundo.player().position.y)


func _estante_abre_a_passagem() -> void:
	var estante: EstanteDeslizante = mundo.node("Mecanicas/EstantePassagem")
	var p := mundo.player()
	mundo.reset_player(Vector2(estante.position.x + EstanteDeslizante.LADO + 24.0, PRIMEIRO_Y))
	await comandos.double_jump_right(1)
	await comandos.hold(KEY_LEFT, 40)
	verifica.check(p.position.x > estante.position.x, "a estante tapa a passagem do primeiro andar")
	await comandos.frames(60)
	await comandos.hold(KEY_LEFT, 160)
	verifica.check(p.position.x < 150 * T, "empurrada, abre caminho (x=%.0f)" % p.position.x)


func _estante_vira_ponte() -> void:
	mundo.reset_player(Vector2(128 * T - 12.0, SEGUNDO_Y))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > SEGUNDO_Y, "sem a estante o pulo duplo nao vence o fosso (%s)" % mundo.player().position)
	var estante: EstanteDeslizante = mundo.node("Mecanicas/EstantePonte")
	estante.position.x = estante.trilho.y - 40.0
	mundo.reset_player(Vector2(estante.position.x - 24.0, SEGUNDO_Y))
	await comandos.hold(KEY_RIGHT, 120)
	verifica.check(estante.position.x == estante.trilho.y and mundo.player().position.y == SEGUNDO_Y,
		"empurrada ate a beira, ela fica sobre o fosso e o pato no piso")
	mundo.reset_player(Vector2(estante.position.x + 40.0, SEGUNDO_Y - EstanteDeslizante.LADO))
	await comandos.double_jump_right(80)
	await comandos.frames(20)
	verifica.check(mundo.player().position.y == SEGUNDO_Y and mundo.player().position.x >= 138 * T - 8.0,
		"de cima dela o pulo vence o resto do fosso (%s)" % mundo.player().position)


func _caixas_empilhadas() -> void:
	print("-- fase 5: duas caixas empilhadas alcancam a prateleira do sotao")
	var p := mundo.player()
	mundo.reset_player(Vector2(2860, SEGUNDO_Y))
	await comandos.double_jump_right(70)
	await comandos.frames(30)
	verifica.check(p.position.y > PRATELEIRA_ALTA_Y, "sem caixa nao alcanca (y=%.0f)" % p.position.y)
	var de_baixo: Caixa = mundo.node("Itens/CaixaEstante1")
	var de_cima: Caixa = mundo.node("Itens/CaixaEstante2")
	# a pilha a 2 blocos da prateleira: rente a ela o pato bate a cabeca por baixo
	de_baixo.position = Vector2(2856, SEGUNDO_Y)
	de_cima.position = Vector2(2856, SEGUNDO_Y - 16.0)
	mundo.reset_player(Vector2(2856, SEGUNDO_Y - 32.0))
	await comandos.frames(3)
	await comandos.double_jump_right(40)
	await comandos.frames(40)
	verifica.check(p.position.y == PRATELEIRA_ALTA_Y, "de cima das duas caixas alcanca (y=%.0f)" % p.position.y)
	verifica.check(PRATELEIRA_ALTA_Y - SOTAO_Y == 3.0 * T, "e dela o pulo duplo chega ao sotao")
	de_baixo.reset_to_start()
	de_cima.reset_to_start()


func _lustre_leva_o_pato() -> void:
	print("-- fase 5: o lustre balanca e leva o pato, sem machucar")
	var lustre: Lustre = mundo.node("Mecanicas/Lustre1")
	var vidas := Game.partida.player_lives
	var aro := lustre.get_rect()
	mundo.reset_player(Vector2(aro.get_center().x, aro.position.y))
	var x_min := aro.get_center().x
	var x_max := x_min
	var sempre_em_cima := true
	for i in lustre.periodo:
		await comandos.frames(1)
		aro = lustre.get_rect()
		x_min = minf(x_min, aro.get_center().x)
		x_max = maxf(x_max, aro.get_center().x)
		var p := mundo.player()
		sempre_em_cima = sempre_em_cima and p.position.y == aro.position.y and absf(p.position.x - aro.get_center().x) < 2.0
	verifica.check(x_max - x_min >= lustre.amplitude * 1.5, "balanca para os dois lados (%.0f px)" % (x_max - x_min))
	verifica.check(sempre_em_cima, "o pato vai junto, em pe no aro")
	verifica.check(Game.partida.player_lives == vidas, "e nao perde coracao")


func _alavanca_abre_a_grade() -> void:
	print("-- fase 5: a alavanca do outro lado do salao abre a primeira grade")
	var grade: Node2D = mundo.node("Mecanicas/GradeAlavanca")
	var alavanca: AcionadorToque = mundo.node("Mecanicas/Alavanca")
	verifica.check(not grade.is_open and alavanca.position.y == ALTO_DOS_LUSTRES_Y, "fechada, com a alavanca no andar de cima")
	mundo.reset_player(alavanca.position)
	await comandos.frames(30)
	verifica.check(grade.is_open, "encostou, a grade sobe")
	mundo.reset_player(alavanca.position + Vector2(48.0, 0.0))
	await comandos.frames(3)
	mundo.reset_player(alavanca.position)
	await comandos.frames(30)
	verifica.check(grade.is_open, "e nao fecha se ele encostar de novo")


func _grade_segura_quatro_segundos() -> void:
	print("-- fase 5: a grade levadica segura 4 s depois que a placa solta")
	var grade: Node2D = mundo.node("Mecanicas/Grade1")
	var placa: Node2D = mundo.node("Mecanicas/PlacaGrade1")
	verifica.check(not grade.is_open and grade.fecha_depois == QUADROS_DA_GRADE, "comeca fechada")
	mundo.reset_player(placa.position + Vector2(16, 0))
	await comandos.frames(10)
	verifica.check(grade.is_open, "o pato na placa ergue a grade")
	mundo.reset_player(placa.position + Vector2(-48, 0))
	await comandos.frames(QUADROS_DA_GRADE - 40)
	verifica.check(grade.is_open, "fora da placa ela ainda fica aberta um tempo")
	await comandos.frames(60)
	verifica.check(not grade.is_open, "e fecha depois de 4 s")


func _caixa_cai_na_placa() -> void:
	print("-- fase 5: a caixa do andar de cima cai na placa e segura a grade")
	var grade: Node2D = mundo.node("Mecanicas/Grade2")
	var placa: Node2D = mundo.node("Mecanicas/PlacaGrade2")
	var andando := (grade.position.x - placa.position.x) / CorpoPato.SPD_ANDANDO
	verifica.check(andando > grade.fecha_depois, "correndo nao da tempo: %.0f quadros andando" % andando)
	var caixa: Caixa = mundo.node("Itens/CaixaGrade")
	caixa.position.x = 306 * T
	mundo.reset_player(Vector2(307 * T + 8.0, caixa.position.y))
	await comandos.hold(KEY_LEFT, 90)
	await comandos.frames(60)
	verifica.check(caixa.position.y == TERREO_Y - 4.0 or caixa.position.y == TERREO_Y, "empurrada no vao, cai no terreo (%s)" % caixa.position)
	await comandos.frames(QUADROS_DA_GRADE + 60)
	verifica.check(grade.is_open, "bem em cima da placa: a grade nao fecha mais")
	caixa.reset_to_start()
