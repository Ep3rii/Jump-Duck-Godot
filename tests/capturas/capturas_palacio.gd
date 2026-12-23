class_name CapturasPalacio
extends RefCounted
## Capturas da Fase 5 (fase4.tscn, o corredor do Rei) e da Fase 6 (fase5.tscn, a sala do trono).

var _apoio: ApoioCapturas
var _pato: Player
var _rei: Node


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _corredor()
	await _gaviaozinho()
	await _corredor_trechos()
	await _duelo()
	await _depois_do_rei()


func _corredor() -> void:
	# Fase 5 (fase4): o corredor do rei
	await _apoio.abrir_sala("fase4")
	await _apoio.quadros_fisica(25)
	await _apoio.shot("22l_fase4_chegada_andando")
	_pato = _apoio.pato()
	await _apoio.quadros_fisica(80)
	await _apoio.shot("22l0_fase4_brejo_entrada_torre")  # o comeco: a lama do brejo virando a torre
	_pato.position = Vector2(260, 544)
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22l1_fase4_porta_da_torre")


func _gaviaozinho() -> void:
	# gaviaozinho novo: patrulha baixa e o "!" crescendo enquanto ele olha o pato
	var gv := _apoio.no("Entidades/Gaviaozinho1")
	gv.position = Vector2(gv.corpo.start_x, gv.corpo.cruise_y)
	gv.corpo.dir = 1
	gv.corpo.cooldown = 0
	gv.corpo.state = "voo"
	Game.partida.debug_invincible = true
	_pato.position = Vector2(gv.corpo.start_x + 44.0, 496)
	gv.corpo.avistar = 24.0
	await _apoio.quadros_fisica(2)
	await _apoio.shot("22l2_fase4_gaviaozinho_avistando")
	for i in 120:
		if gv.corpo.state == "investida":
			break
		await _apoio.quadros_fisica(1)
	await _apoio.quadros_fisica(6)
	await _apoio.shot("22l3_fase4_gaviaozinho_investida")
	for i in 120:
		if gv.corpo.state == "recuperacao":
			break
		await _apoio.quadros_fisica(1)
	await _apoio.quadros_fisica(10)
	await _apoio.shot("22l4_fase4_gaviaozinho_recuperacao")
	Game.partida.debug_invincible = false


func _corredor_trechos() -> void:
	_apoio.tirar_da_tela("enemy")
	for pt in [[Vector2(582, 528), "22m_fase4_escada"], [Vector2(992, 544), "22n_fase4_chave_porta"],
			[Vector2(1128, 544), "22n1_fase4_checkpoint_invisivel"],
			[Vector2(6040, 544), "22o_fase4_caixa_placa"], [Vector2(3300, 544), "22p_fase4_plataforma"]]:
		_pato.position = pt[0]
		_pato.corpo.player_state = "alive"
		await _apoio.frames(70)
		await _apoio.shot(pt[1])
	var saida4 := _apoio.no("Itens/Saida")
	_pato.position = saida4.position + Vector2(-40, 0)
	await _apoio.quadros_fisica(60)
	await _apoio.shot("22q_fase4_placa_tapete_tochas")


func _duelo() -> void:
	# Fase 6 (fase5): a sala do trono e o duelo
	await _apoio.abrir_sala("fase5")
	await _apoio.frames(70)
	await _apoio.shot("22r_fase5_inicio")
	_pato = _apoio.pato()
	_rei = _apoio.no("Entidades/Gaviao")
	_pato.position = Vector2(1260 + SecaoFase5.X0, 240 + SecaoFase5.Y0)
	await _apoio.espera_estado(_rei, "fala")
	await _apoio.quadros_fisica(60)
	await _apoio.shot("22s_fase5_rei_fala")
	Game.legendas.pular_todas()  # a fala que espera o jogador nao fica aberta por cima do duelo
	_rei.ciclo.force_state("atordoado", 999)
	await _apoio.quadros_fisica(10)
	await _apoio.shot("22t_fase5_rei_tonto")
	_rei.hp = 1
	_rei._hurt_until = -1
	_pato.position = Vector2(_rei.position.x, 198 + SecaoFase5.Y0)
	_pato.corpo.spdv = 2.0
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22u_fase5_rei_desafia")


func _depois_do_rei() -> void:
	for i in 300:  # o Rei foge voando e some (ou desiste de esperar)
		if not is_instance_valid(_rei):
			break
		await _apoio.quadros_fisica(1)
	for i in 700:
		await _apoio.quadros_fisica(1)
		if _apoio.arvore.get_first_node_in_group("chave_rei") != null and not is_instance_valid(_rei):
			break
	await _apoio.frames(40)
	await _apoio.shot("22v_fase5_chave_dourada")
	_pato.position = Vector2(1620 + SecaoFase5.X0, 224 + SecaoFase5.Y0)
	await _apoio.frames(60)
	await _apoio.shot("22w_fase5_subida_saida")  # depois do Rei, a escadinha ate a placa
	_pato.position = Vector2(1690 + SecaoFase5.X0, 192 + SecaoFase5.Y0)
	await _apoio.frames(60)
	await _apoio.shot("22w1_fase5_placa_no_alto")
