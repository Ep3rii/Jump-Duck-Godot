class_name SecaoFase1Novidades
extends RefCounted
## Fase 2 do jogo (id fase1), alongada em 2026-12-21: a carroca que desce a ladeira e vira degrau, a toca
## das raposas com a arvore oca, as tabuas que balancam e a lama funda (decisao do dono: so atrasa).

const T := 16.0
const BASE := 33  # linha do chao de altura 0 (caminho_longo_partes/relevo.py)
const FIM_DA_VALA := 142 * T
const ESPERA_CARROCA := 500  # quadros: a descida leva uns 300

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var percurso: PercursoTeste


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	percurso = contexto.percurso


func rodar() -> void:
	await _vala_sem_a_carroca()
	await _carroca_desce_a_ladeira()
	await _carroca_vira_degrau()
	await _carroca_espera_o_pato()
	await _flor_de_cima_da_carroca()
	await _toca_em_ziguezague()
	_toca_sem_libelulas()
	_pilares_de_um_chao_so()
	await _arvore_oca()
	await _tabuas_que_balancam()
	await _lama_so_atrasa()


func _pe(altura: int) -> float:
	return (BASE - altura) * T


func _coluna(coluna: int) -> float:
	return coluna * T + T * 0.5


func _carroca() -> Carroca:
	return mundo.node("Mecanicas/Carroca")


func _vala_sem_a_carroca() -> void:
	print("-- estrada: a carroca da ladeira")
	mundo.reset_player(Vector2(FIM_DA_VALA - 12.0, _pe(-2)))
	await comandos.double_jump_right(70)
	verifica.check(mundo.player().position.x < FIM_DA_VALA, "sem a carroca nao se sai da vala pela frente (%s)" % [mundo.player().position])


## Empurra ate ela se soltar.
func _soltar_carroca() -> void:
	var carroca := _carroca()
	mundo.reset_player(Vector2(carroca.position.x - 34.0, _pe(4)))
	await comandos.frames(3)
	comandos.key_event(KEY_RIGHT, true)
	for i in 240:
		await comandos.frames(1)
		if carroca.estado != Carroca.Estado.PARADA:
			break
	comandos.key_event(KEY_RIGHT, false)
	await comandos.frames(2)


func _esperar_encostar() -> void:
	for i in ESPERA_CARROCA:
		if _carroca().estado == Carroca.Estado.ENCOSTADA:
			return
		await comandos.frames(1)


func _voltar_carroca() -> void:
	mundo.reset_player(Vector2(1200.0, _pe(1)))
	await comandos.frames(3)


func _carroca_desce_a_ladeira() -> void:
	var carroca := _carroca()
	var raposa: Enemy = mundo.node("Entidades/Raposa6")
	var inicio := carroca.position
	raposa.position = Vector2(_coluna(126), _pe(1))  # (parar_inimigos tira todos do mapa)
	await comandos.frames(30)
	verifica.check(carroca.position == inicio, "parada ela nao anda sozinha")
	await _soltar_carroca()
	verifica.check(carroca.estado == Carroca.Estado.SOLTA, "empurrada ate a beira, ela se solta (x=%.0f)" % carroca.position.x)
	await _esperar_encostar()
	verifica.check(carroca.position == Vector2(FIM_DA_VALA - 24.0, _pe(-2)), "desce rolando e encosta no fim da vala (%s)" % [carroca.position])
	verifica.check(not is_instance_valid(raposa) or raposa.derrotado, "derruba a raposa do caminho")
	verifica.check(Game.partida.player_lives > 0 and mundo.player().corpo.player_state == "alive", "e nao machuca o pato")


func _carroca_vira_degrau() -> void:
	mundo.reset_player(Vector2(FIM_DA_VALA - 72.0, _pe(-2)))
	await percurso.hop_to(FIM_DA_VALA - 24.0, _pe(0))
	verifica.check(mundo.player().position.y == _pe(0), "sobe nela (%s)" % [mundo.player().position])
	await percurso.hop_to(FIM_DA_VALA + 24.0, _pe(3))
	verifica.check(mundo.player().position.y == _pe(3), "e dela para o barranco (%s)" % [mundo.player().position])
	await _voltar_carroca()
	verifica.check(_carroca().estado == Carroca.Estado.PARADA and _carroca().position.y == _pe(4), "voltando para longe, ela reaparece no alto")


func _carroca_espera_o_pato() -> void:
	await _soltar_carroca()
	var vidas := Game.partida.player_lives
	mundo.reset_player(Vector2(FIM_DA_VALA - 9.0, _pe(-2)))
	await comandos.frames(ESPERA_CARROCA)
	verifica.check(_carroca().estado == Carroca.Estado.SOLTA and Game.partida.player_lives == vidas and mundo.player().position.y == _pe(-2),
		"com o pato no canto da vala ela espera (%s)" % [_carroca().position])
	mundo.reset_player(Vector2(FIM_DA_VALA - 120.0, _pe(-2)))
	await _esperar_encostar()
	verifica.check(_carroca().estado == Carroca.Estado.ENCOSTADA, "ele saiu: ela encosta")
	await _voltar_carroca()


func _flor_de_cima_da_carroca() -> void:
	await _soltar_carroca()
	var carroca := _carroca()
	mundo.reset_player(carroca.position + Vector2(0.0, -Carroca.TAMANHO.y))
	for i in ESPERA_CARROCA:
		if carroca.position.x >= 117 * T:
			break
		await comandos.frames(1)
	verifica.check(absf(mundo.player().position.x - carroca.position.x) < 4.0, "a carroca leva quem esta em cima (%s)" % [mundo.player().position])
	var flores := Game.partida.current_collectibles
	await percurso.hop_to(_coluna(125), _pe(6))
	verifica.check(mundo.player().position.y == _pe(6) and Game.partida.current_collectibles == flores + 1,
		"dela se pula para a laje da flor (%s)" % [mundo.player().position])


func _toca_em_ziguezague() -> void:
	print("-- bosque: a toca das raposas")
	var vidas := Game.partida.player_lives
	mundo.reset_player(Vector2(_coluna(283), _pe(9)))
	await comandos.play(150, [KEY_RIGHT])
	verifica.check(mundo.player().position.y == _pe(5) and mundo.player().position.x < 290 * T,
		"o andar de cima acaba numa parede e desce para o do meio (%s)" % [mundo.player().position])
	mundo.reset_player(Vector2(_coluna(263), _pe(5)))
	await comandos.play(60, [KEY_LEFT])
	verifica.check(mundo.player().position.y == _pe(1) and Game.partida.player_lives == vidas,
		"o do meio volta para a esquerda e desce para o de baixo, sem machucar (%s)" % [mundo.player().position])
	var flores := Game.partida.current_collectibles
	await comandos.play(80, [KEY_LEFT])
	verifica.check(Game.partida.current_collectibles == flores + 1, "e la no nicho, para tras, fica a flor")
	verifica.check(is_nan(_penumbra_na_toca()), "a toca e clara (decisao do dono)")


## Escuro do fundo no meio da toca, ou NAN quando a fase nao tem trecho escuro.
func _penumbra_na_toca() -> float:
	var trecho: Vector4 = (mundo.node("Fundo") as FundoFase).trecho_escuro
	return NAN if trecho == Vector4.ZERO else trecho.x


func _arvore_oca() -> void:
	var de := Vector2(_coluna(293), _pe(1))
	for lance: Array in [[298, 4], [293, 7], [298, 10], [301, 12]]:
		mundo.reset_player(de)
		await comandos.frames(3)
		de = Vector2(_coluna(lance[0]), _pe(lance[1]))
		await percurso.hop_to(_coluna(lance[0]), _pe(lance[1]), 70)
		verifica.check(mundo.player().position.y == _pe(lance[1]), "arvore oca: sobe para a altura %d (%s)" % [lance[1], mundo.player().position])


func _tabuas_que_balancam() -> void:
	print("-- ponte: as tabuas que balancam")
	var tabuas: Array[Lustre] = [mundo.node("Mecanicas/Balanco1"), mundo.node("Mecanicas/Balanco2"), mundo.node("Mecanicas/Balanco3")]
	var menor_vao := INF
	for quadro in tabuas[0].periodo:
		for i in 2:
			var folga := tabuas[i + 1].position.x + tabuas[i + 1].deslocamento_do_aro(quadro).x \
				- tabuas[i].position.x - tabuas[i].deslocamento_do_aro(quadro).x - Lustre.LARGURA
			menor_vao = minf(menor_vao, folga)
	verifica.check(menor_vao >= 8.0, "duas tabuas vizinhas nunca se encostam (%.0f px)" % menor_vao)
	mundo.reset_player(tabuas[0].get_rect().position + Vector2(24.0, 0.0))
	await comandos.frames(120)
	verifica.check(absf(mundo.player().position.x - tabuas[0].get_rect().get_center().x) < 3.0, "a tabua leva o pato no balanco")
	for i in 2:
		await _esperar_perto(tabuas[i], tabuas[i + 1])
		await percurso.hop_to(tabuas[i + 1].get_rect().get_center().x, tabuas[i + 1].get_rect().position.y)
		await comandos.frames(20)
		verifica.check(absf(mundo.player().position.y - tabuas[i + 1].get_rect().position.y) <= 1.0, "pula para a tabua %d (%s)" % [i + 2, mundo.player().position])


func _esperar_perto(esta: Lustre, outra: Lustre) -> void:
	for i in esta.periodo + 10:
		var vao := outra.get_rect().position.x - esta.get_rect().end.x
		if vao < 60.0 and outra.last_delta.x < 0.0:
			return
		await comandos.frames(1)


func _lama_so_atrasa() -> void:
	print("-- beira do brejo: a lama funda")
	var lama: LamaFunda = mundo.node("Mecanicas/Lama1")
	var vidas := Game.partida.player_lives
	mundo.reset_player(lama.position + Vector2(24.0, 0.0))
	await comandos.frames(120)
	var p := mundo.player()
	verifica.check(p.position.y == lama.position.y and Game.partida.player_lives == vidas, "parado nela o pato nao afunda nem se machuca")
	var x0 := p.position.x
	await comandos.hold(KEY_RIGHT, 40)
	verifica.check(absf(p.position.x - x0 - 40.0) <= 3.0, "anda na metade da velocidade (%.0f px em 40 quadros)" % (p.position.x - x0))
	mundo.reset_player(Vector2(_coluna(541), _pe(0)))
	await comandos.frames(2)
	comandos.key_event(KEY_SPACE, true)
	var mais_alto := p.position.y
	for i in 40:
		await comandos.frames(1)
		mais_alto = minf(mais_alto, p.position.y)
	comandos.key_event(KEY_SPACE, false)
	await comandos.frames(20)
	verifica.check(_pe(0) - mais_alto < 25.0 and _pe(0) - mais_alto > T, "pula mais baixo, mas sai da poca (%.0f px)" % (_pe(0) - mais_alto))
	await percurso.hop_to(_coluna(543), _pe(1))
	verifica.check(p.position.y == _pe(1), "e chega na ilha (%s)" % [p.position])


## Revisao da arte (2026-12-22): os bichinhos do ar livre nao voam dentro da toca nem do tronco oco.
func _toca_sem_libelulas() -> void:
	var bichos := (mundo.node("Ambiente") as Ambiente).bichos
	var na_toca := Rect2(_coluna(258), _pe(13), 29 * T, 16 * T)  # ate dentro do buraco do piso
	var no_tronco := Rect2(_coluna(293), _pe(12), 6 * T, 10 * T)
	for lugar: Rect2 in [na_toca, no_tronco]:
		for k in 20:
			bichos.reiniciar()
			bichos.atualizar(lugar)
		var dentro := bichos.lista.filter(func(b: Array) -> bool: return lugar.has_point(b[BichosAmbiente.POS]))
		verifica.check(dentro.is_empty(), "nenhum bichinho nasce em %s (%d)" % [lugar, dentro.size()])


func _pilares_de_um_chao_so() -> void:
	var secas: TileMapLayer = mundo.node("Terreno")
	var umidas: TileMapLayer = mundo.node("TerrenoUmido")
	for pilar: Vector3i in [Vector3i(350, 356, 8), Vector3i(363, 366, 12), Vector3i(386, 392, 9), Vector3i(414, 420, 9)]:
		var linha := BASE - pilar.z
		var tipos := {}
		for coluna in range(pilar.x, pilar.y + 1):
			for y in range(linha, linha + 6):
				tipos[umidas.get_cell_source_id(Vector2i(coluna, y)) != -1] = true
				if secas.get_cell_source_id(Vector2i(coluna, y)) == umidas.get_cell_source_id(Vector2i(coluna, y)):
					tipos["buraco"] = true
		verifica.check(tipos.size() == 1, "pilar da coluna %d com um chao so (%s)" % [pilar.x, tipos.keys()])
