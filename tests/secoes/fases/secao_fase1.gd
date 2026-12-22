class_name SecaoFase1
extends RefCounted
## Fase 2 do jogo (id fase1): o caminho longo da fazenda ao brejo (tools/fases/caminho_longo.py).
## Quatro trechos: estrada, bosque, ponte quebrada e beira do brejo. O que entrou quando a fase cresceu
## (carroca, toca, tabuas que balancam e lama, 2026-12-21) fica em SecaoFase1Novidades.

const T := 16.0
const BASE := 33  # linha do chao de altura 0 (caminho_longo_partes/relevo.py)

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste
var _novidades: SecaoFase1Novidades


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso
	_novidades = SecaoFase1Novidades.new(contexto)


func rodar() -> void:
	_fase_carregada()
	await _buraco_sem_fundo()
	await _atalho_das_lajes()
	await _subida_sobre_o_laguinho()
	await _muro_com_uma_caixa()
	await _ponte_quebrada()
	await _duas_caixas_no_brejo()
	await _novidades.rodar()
	await _transicao_para_o_brejo()
	await _saida()


## y (px) do pe em cima de um chao com essa altura em blocos.
func _pe(altura: int) -> float:
	return (BASE - altura) * T


func _coluna(coluna: int) -> float:
	return coluna * T + T * 0.5


func _fase_carregada() -> void:
	print("-- fase 2 (caminho: da fazenda ao brejo)")
	verifica.check(Game.estado.current_level_name == "fase1" and Game.partida.total_collectibles == 10, "o caminho tem 10 flores (%d)" % Game.partida.total_collectibles)
	verifica.check(Game.sala.room_width == 9696, "quatro vezes o tamanho de antes (%d px)" % Game.sala.room_width)
	verifica.check(Game.audio.musica_atual == "caminho" and Game.audio.ambiente_atual == "fazenda",
		"musica e ambiente do caminho (%s, %s)" % [Game.audio.musica_atual, Game.audio.ambiente_atual])
	verifica.check((mundo.node("Ambiente") as Ambiente).clima.tipo == "", "no caminho nao chove")
	var fundo: FundoFase = mundo.node("Fundo")
	verifica.check(fundo.tema == TemasFundo.Tema.CAMINHO and fundo.has_node("Torre"), "dia claro, torre longe ao fundo")
	var inimigos := arvore.get_nodes_in_group("enemy")
	var aguias := inimigos.filter(func(e: Node) -> bool: return e.scene_file_path.ends_with("aguia.tscn"))
	verifica.check(inimigos.size() == 13 and aguias.is_empty(), "10 raposas e 3 cobras, sem aguia (%d)" % inimigos.size())
	verifica.check(arvore.get_nodes_in_group("dica").is_empty(), "sem placa")
	verifica.check(arvore.get_nodes_in_group("checkpoint").size() == 8, "um checkpoint por trecho dificil")


func _buraco_sem_fundo() -> void:
	mundo.parar_inimigos()
	mundo.reset_player(Vector2(290, _pe(0)))
	await comandos.play(45, [KEY_RIGHT])
	await comandos.frames(70)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1 and mundo.player().position.x < 100.0,
		"cair no buraco custa 1 vida e volta ao inicio (%s)" % [mundo.player().position])


func _atalho_das_lajes() -> void:
	print("-- estrada: atalho por cima")
	mundo.reset_player(Vector2(_coluna(47), _pe(2)))
	await percurso.hop_to(_coluna(51), _pe(4))
	verifica.check(mundo.player().position.y == _pe(4), "do degrau sobe na primeira laje (%s)" % [mundo.player().position])
	await percurso.hop_to(_coluna(58), _pe(4))
	mundo.reset_player(Vector2(_coluna(59), _pe(4)))
	await percurso.hop_to(_coluna(68), _pe(5))
	await comandos.hold(KEY_RIGHT, 14)
	verifica.check(mundo.player().position.y == _pe(5) and Game.partida.current_collectibles >= 1,
		"de laje em laje chega na flor (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(_coluna(69), _pe(5)))
	var vidas := Game.partida.player_lives
	await comandos.play(50, [KEY_RIGHT], {8: KEY_SPACE})
	await comandos.frames(20)
	verifica.check(Game.partida.player_lives == vidas and mundo.player().position.y == _pe(1),
		"pular da laje para o chao nao machuca (%s)" % [mundo.player().position])


func _subida_sobre_o_laguinho() -> void:
	print("-- bosque: ziguezague sobre o laguinho")
	var vidas := Game.partida.player_lives
	mundo.reset_player(Vector2(_coluna(195), _pe(9)))
	await comandos.frames(90)
	verifica.check(mundo.player().corpo.swim == "surface" or mundo.player().position.y == _pe(6), "cair da subida nao machuca")
	verifica.check(Game.partida.player_lives == vidas, "a agua embaixo segura a queda")
	mundo.reset_player(Vector2(_coluna(197), _pe(1) + 6.0))  # (ao lado da laje, nao embaixo)
	await comandos.frames(4)
	await percurso.hop_to(_coluna(201), _pe(3))
	verifica.check(mundo.player().position.y == _pe(3), "da agua sobe na primeira laje (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(_coluna(199), _pe(3)))
	await percurso.hop_to(_coluna(195), _pe(6))
	verifica.check(mundo.player().position.y == _pe(6), "vira e sobe na segunda (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(_coluna(196), _pe(6)))
	await percurso.hop_to(_coluna(200), _pe(9))
	verifica.check(mundo.player().position.y == _pe(9), "vira e sobe na terceira (%s)" % [mundo.player().position])
	await percurso.hop_to(_coluna(206), _pe(12))
	verifica.check(mundo.player().position.y == _pe(12), "chega ao alto do penhasco (%s)" % [mundo.player().position])


func _muro_com_uma_caixa() -> void:
	print("-- bosque: muro de 4 com a caixa")
	var caixa: Caixa = mundo.node("Itens/Caixa1")
	mundo.reset_player(Vector2(_coluna(310), _pe(12)))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > _pe(16), "sem a caixa o muro nao se pula (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(caixa.position.x - 18.0, _pe(12)))
	await comandos.play(130, [KEY_RIGHT])
	verifica.check(absf(caixa.position.x - (312 * T - 8.0)) <= 1.0, "empurrada, a caixa encosta no muro (x=%.0f)" % caixa.position.x)
	mundo.reset_player(Vector2(caixa.position.x, _pe(13)))
	await comandos.frames(2)
	await comandos.double_jump_right(40)
	await comandos.frames(20)
	verifica.check(mundo.player().position.y == _pe(16), "de cima dela sobe (%s)" % [mundo.player().position])


func _esperar_plataforma(plataforma: Node2D, t: float) -> void:
	for i in 900:
		if plataforma._t == t and plataforma._wait > 20:
			return
		await comandos.frames(1)


## Cada plataforma leva o pato ate o apoio seguinte, com tempo de sobra para o pulo.
func _ponte_quebrada() -> void:
	print("-- ponte quebrada: plataformas ate o outro lado")
	var trechos := [["Ponte1", _coluna(352), 8], ["Ponte2", _coluna(364), 12], ["Ponte3", _coluna(383), 11]]
	for trecho: Array in trechos:
		var ponte: Node2D = mundo.node("Mecanicas/" + trecho[0])
		await _esperar_plataforma(ponte, 0.0)
		mundo.reset_player(ponte.position + Vector2(24, -16))
		await _esperar_plataforma(ponte, 1.0)
		await percurso.hop_to(trecho[1], _pe(trecho[2]))
		verifica.check(mundo.player().position.y == _pe(trecho[2]),
			"%s leva ate o apoio seguinte (%s)" % [trecho[0], mundo.player().position])
	var ida: Node2D = mundo.node("Mecanicas/Ponte4")
	var volta: Node2D = mundo.node("Mecanicas/Ponte5")
	await _esperar_plataforma(ida, 0.0)
	mundo.reset_player(ida.position + Vector2(24, -16))
	await _esperar_plataforma(ida, 1.0)
	verifica.check(volta.position.x - (ida.position.x + 48.0) <= 4.0 * T, "no meio do vao as duas ficam a um pulo (%.0f px)" % (volta.position.x - ida.position.x - 48.0))
	await percurso.hop_to(volta.position.x + 24.0, _pe(9))
	verifica.check(mundo.player().position.y == _pe(9) and mundo.player().position.x > volta.position.x - 8.0,
		"troca de plataforma no ar (%s)" % [mundo.player().position])


func _duas_caixas_no_brejo() -> void:
	print("-- beira do brejo: muro de 5 com duas caixas")
	var de_baixo: Caixa = mundo.node("Itens/Caixa3")
	var de_cima: Caixa = mundo.node("Itens/Caixa2")
	var encostada := 500 * T - 8.0
	de_baixo.position = Vector2(encostada, _pe(2))
	mundo.reset_player(Vector2(encostada, _pe(3)))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y > _pe(7), "com uma caixa so nao sobe (%s)" % [mundo.player().position])
	de_cima.position = Vector2(encostada, _pe(3))
	await comandos.frames(10)
	mundo.reset_player(Vector2(encostada, _pe(4)))
	await comandos.frames(2)
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.y == _pe(7), "com as duas empilhadas sobe (%s)" % [mundo.player().position])


func _transicao_para_o_brejo() -> void:
	print("-- fase 2: transicao gradual da fazenda para o brejo")
	var ambiente: Ambiente = mundo.node("Ambiente")
	verifica.check(ambiente.tipo != TipoAmbiente.Tipo.BREJO, "a fase 2 nao vira brejo inteira (tipo %d)" % ambiente.tipo)
	var lama: TileMapLayer = mundo.node("TerrenoSeguinte")
	verifica.check(mundo.node("TerrenoUmido") != null and lama.tile_set.resource_path.ends_with("brejo_solida.tres"),
		"o chao vai ficando umido e termina na lama do brejo")
	var fundo: FundoFase = mundo.node("Fundo")
	verifica.check(fundo.tema_do_fim == TemasFundo.Tema.BREJO and fundo.muda_entre.y - fundo.muda_entre.x >= 480.0,
		"o fundo passa do campo para o brejo aos poucos (%s)" % fundo.muda_entre)
	# (sem janela o Godot nao compila shader: aqui se confere que a funcao do quadriculado foi junto)
	var passagem := (fundo.get_child(fundo.get_child_count() - 1) as CanvasItem).material as ShaderMaterial
	verifica.check(passagem != null and passagem.shader.code.contains("float bayer4("), "a passagem e em quadriculado")
	await comandos.frames(3)
	var celula: Vector2i = lama.get_used_cells()[0]
	verifica.check(ambiente.bichos.tipo_em(Vector2(celula.x * 16 + 8, celula.y * 16 - 24)) == TipoAmbiente.Tipo.BREJO
		and ambiente.bichos.tipo_em(Vector2(200, _pe(0) - 54.0)) != TipoAmbiente.Tipo.BREJO,
		"bichos pelo chao: vaga-lume sobre a lama do brejo, borboleta no comeco da fase")


func _saida() -> void:
	await mundo.concluir()
	verifica.check(Game.estado.game_state == "complete" and Game.progresso.best.has("fase1"), "saida conclui a fase 2 e salva")
	verifica.check(Game.layout_menus.atual()[0]["label"] == "PRÓXIMA FASE", "fase 2 leva a fase 3")
	Game.acoes_menu.executar("PRÓXIMA FASE")
	await mundo.wait_level()
