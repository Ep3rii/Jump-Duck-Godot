class_name SecaoFase4Corredor
extends RefCounted
## Fase 5 do jogo (id fase4), refeita em 2026-12-21: os quatro trechos do corredor (portaria com a
## segunda chave, biblioteca com as caixas empilhadas, salao dos lustres e antecamara), o lustre
## que leva o pato sem machucar e a grade levadica que segura 4 s depois que a placa solta.

const CHAO_Y := 336.0
const PRATELEIRA_ALTA_Y := 256.0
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
	await _caixas_empilhadas()
	await _lustre_leva_o_pato()
	await _grade_segura_quatro_segundos()
	_grade_longe_da_placa()


func _trechos() -> void:
	print("-- fase 5: o corredor longo em quatro trechos")
	verifica.check(Game.sala.room_width == 6400, "fase longa (%d px)" % Game.sala.room_width)
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 6, "seis checkpoints")
	var vidas := arvore.current_scene.find_children("Vida*", "", true, false)
	verifica.check(vidas.size() == 2, "duas vidas (%d)" % vidas.size())
	var inimigos := arvore.get_nodes_in_group("enemy")
	var aguias := inimigos.filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(aguias.is_empty() and inimigos.size() == 8, "oito gavioezinhos e nenhuma aguia (%d inimigos)" % inimigos.size())
	verifica.check(arvore.current_scene.find_children("Lustre*", "Node2D", true, false).size() == 5, "cinco lustres no salao")


func _segunda_chave() -> void:
	print("-- fase 5: a segunda chave fica no nicho da sala da guarda")
	var porta: Node2D = mundo.node("Mecanicas/Porta2")
	var chave: Node2D = mundo.node("Itens/Chave2")
	verifica.check(porta.trancada and chave.position.y < CHAO_Y - 150.0, "nicho alto e segunda porta trancada")
	Game.partida.keys = 0
	mundo.reset_player(chave.position)
	await comandos.frames(3)
	verifica.check(Game.partida.keys == 1, "pega a chave do nicho")
	mundo.reset_player(Vector2(porta.position.x - 24.0, CHAO_Y))
	Input.action_press("right")
	await comandos.frames(30)
	Input.action_release("right")
	await comandos.frames(30)
	verifica.check(porta.is_open and Game.partida.keys == 0, "ela abre a porta da biblioteca")


func _caixas_empilhadas() -> void:
	print("-- fase 5: duas caixas empilhadas alcancam a prateleira alta")
	var p := mundo.player()
	mundo.reset_player(Vector2(2790, CHAO_Y))
	await comandos.double_jump_right(70)
	await comandos.frames(30)
	verifica.check(p.position.y > PRATELEIRA_ALTA_Y, "sem caixa nao alcanca (y=%.0f)" % p.position.y)
	var de_baixo: Caixa = mundo.node("Itens/CaixaEstante1")
	var de_cima: Caixa = mundo.node("Itens/CaixaEstante2")
	# a pilha a 2 blocos da prateleira: rente a ela o pato bate a cabeca por baixo
	de_baixo.position = Vector2(2776, CHAO_Y)
	de_cima.position = Vector2(2776, CHAO_Y - 16.0)
	mundo.reset_player(Vector2(2776, CHAO_Y - 32.0))
	await comandos.frames(3)
	await comandos.double_jump_right(40)
	await comandos.frames(40)
	verifica.check(p.position.y == PRATELEIRA_ALTA_Y, "de cima das duas caixas alcanca (y=%.0f)" % p.position.y)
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
	var caixa: Caixa = mundo.node("Itens/CaixaGrade")
	caixa.position = placa.position + Vector2(16, 0)
	await comandos.frames(QUADROS_DA_GRADE + 60)
	verifica.check(grade.is_open, "com a caixa na placa ela nao fecha")
	caixa.reset_to_start()
	await comandos.frames(QUADROS_DA_GRADE + 30)


func _grade_longe_da_placa() -> void:
	var grade: Node2D = mundo.node("Mecanicas/Grade2")
	var placa: Node2D = mundo.node("Mecanicas/PlacaGrade2")
	var andando := (grade.position.x - placa.position.x) / CorpoPato.SPD_ANDANDO
	verifica.check(andando > grade.fecha_depois, "a segunda grade fica longe demais para correr: pede a caixa (%.0f quadros andando)" % andando)
