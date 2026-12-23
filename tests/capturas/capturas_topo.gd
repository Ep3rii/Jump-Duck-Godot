class_name CapturasTopo
extends RefCounted
## Capturas da Fase 10 (fase_final.tscn): terraco, viveiro e a luta com o Rei Gaviao.

var _apoio: ApoioCapturas
var _pato: Player
var _rei: Node


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _terraco_e_viveiro()
	await _golpes_do_rei()
	await _caixa_e_etapa2()


func _terraco_e_viveiro() -> void:
	# Fase 10 (fase_final): terraco, telhados, viveiro, revoada e chefe
	await _apoio.abrir_sala("fase_final")
	await _apoio.quadros_fisica(30)
	await _apoio.shot("23g_1_final_na_casinha")  # o pato sai da casinha da escada pelo tapete
	_pato = _apoio.pato()
	_pato.position = Vector2(570, 400)
	await _apoio.quadros_fisica(60)
	await _apoio.shot("23g_final_gaiola")  # terraco a ceu aberto, tarde sombria
	_pato.position = Vector2(4128, 416)
	await _apoio.quadros_fisica(30)
	await _apoio.shot("23g2_final_viveiro")


func _golpes_do_rei() -> void:
	_rei = _apoio.no("Entidades/Gaviao")
	_pato.position = Vector2(300 + 7856, 320)
	for i in 1200:  # as falas do Rei antes da luta (passam sozinhas: falas_automaticas) levam alguns segundos
		if not is_instance_valid(_rei) or not _rei.corpo.state in ["espera", "fala"]:
			break
		await _apoio.quadros_fisica(1)
	await _apoio.espera_estado(_rei, "aviso")
	await _apoio.quadros_fisica(10)
	await _apoio.shot("23h_final_aviso_mergulho")
	await _apoio.espera_estado(_rei, "mergulho")
	await _apoio.quadros_fisica(8)
	await _apoio.shot("23i_final_mergulho")
	_rei.position = Vector2(222 + 7856, 311)
	_rei.corpo.dir = 1
	_rei.ciclo.force_state("carga_aviso", 20)
	_pato.position = Vector2(248 + 7856, 272)
	await _apoio.quadros_fisica(10)
	await _apoio.shot("23j_final_carga_aviso")
	await _apoio.espera_estado(_rei, "investida")
	await _apoio.quadros_fisica(16)
	await _apoio.shot("23k_final_investida")
	_pato.position = Vector2(_rei.position.x + 6.0, _rei.position.y - 14.0)
	_pato.corpo.spdv = 4.0
	await _apoio.quadros_fisica(3)
	await _apoio.shot("23k1_final_pisao_na_investida")
	_rei._hurt_until = -1
	_rei.position = Vector2(470 + 7856, 312)
	_rei.ciclo.force_state("atordoado", 999)
	await _apoio.espera_estado(_rei, "atordoado")
	await _apoio.quadros_fisica(10)
	await _apoio.shot("23l_final_atordoado")


func _caixa_e_etapa2() -> void:
	# a caixa arremessada atordoa o Rei no voo: ele despenca (caindo) e fica tonto no chao
	_rei._hurt_until = -1
	_pato.position = Vector2(330 + 7856, 320)
	_pato.corpo.spdv = 0.0
	await _apoio.quadros_fisica(30)
	_rei._hurt_until = -1
	_rei.position = Vector2(370 + 7856, 258)
	_rei.ciclo.force_state("voo", 999)
	var cx_f := _apoio.no("Itens/Caixa1")
	cx_f.position = _rei.position + Vector2(-10, 8)
	cx_f.corpo.state = "thrown"
	cx_f.acerto.acertado = null
	cx_f.corpo.vel = Vector2(3.5, -1)
	_pato.position = Vector2(330 + 7856, 320)
	await _apoio.quadros_fisica(6)
	await _apoio.shot("23l1_final_caixa_atordoa")
	await _apoio.espera_estado(_rei, "atordoado")
	await _apoio.quadros_fisica(10)
	await _apoio.shot("23l2_final_tonto_pela_caixa")
	_pato.position = Vector2(256 + 7856, 272)  # em cima de um meio-bloco da arena
	await _apoio.quadros_fisica(30)
	await _apoio.shot("23l3_final_meio_bloco")
	_rei.hp = 6
	_rei._hurt_until = -1
	_rei.ciclo.force_state("atordoado", 999)
	_pato.position = Vector2(_rei.position.x, 278)
	_pato.corpo.spdv = 2.0
	await _apoio.quadros_fisica(30)
	await _apoio.shot("23m_final_etapa2")
	Game.partida.debug_invincible = false
