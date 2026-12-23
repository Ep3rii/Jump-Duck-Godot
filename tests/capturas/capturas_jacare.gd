class_name CapturasJacare
extends RefCounted
## Capturas da Fase 4 (fase3.tscn): a arena do jacare gigante, golpe por golpe.

var _apoio: ApoioCapturas
var _pato: Player
var _jacare: Node


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _entrada_na_arena()
	await _salto_e_mordida()
	await _esquiva_e_rabada()
	await _investida()
	await _preso_no_tronco()
	await _derrota()


func _entrada_na_arena() -> void:
	# Fase 3: arena do jacare gigante
	await _apoio.abrir_sala("fase3")
	await _apoio.frames(30)
	await _apoio.shot("22g_fase3_inicio")
	_pato = _apoio.pato()
	# espera a entrada andando acabar (durante ela o pato volta sozinho para o ponto inicial)
	for i in 240:
		if _pato.corpo.player_state != "chegando":
			break
		await _apoio.frames(1)
	_pato.position = Vector2(SecaoFase3.X0 + 838.0, 304)  # entra: a arena fecha e a tela inteira e a arena
	await _apoio.quadros_fisica(60)  # espera o deslize da camera
	await _apoio.shot("22g2_fase3_arena_fechada")
	Game.partida.debug_invincible = true
	_pato.position = Vector2(SecaoFase3.X0 + 960.0, 290)
	await _apoio.quadros_fisica(30)
	await _apoio.shot("22g3_fase3_pato_no_tronco")


func _salto_e_mordida() -> void:
	_jacare = _apoio.no("Entidades/JacareGigante")
	Game.partida.debug_invincible = true
	_pato.position = Vector2(SecaoFase3.X0 + 1072.0, 256)
	await _apoio.quadros_fisica(60)
	_jacare.position.x = SecaoFase3.X0 + 1010.0
	_jacare.ciclo.force_state("aviso", 999)
	_jacare.position.y = _jacare.corpo.surface() + _jacare.corpo.DEEP
	await _apoio.quadros_fisica(20)
	await _apoio.shot("22h_fase3_bolhas")
	_jacare.corpo.target_x = SecaoFase3.X0 + 1072.0
	_jacare.position.x = SecaoFase3.X0 + 1072.0
	_jacare.nado.start_leap(_pato)
	await _apoio.quadros_fisica(14)
	await _apoio.shot("22i_fase3_salto")
	# o bote vai para a ponta do tronco em que o pato esta (aviso: bolhas e a boca abrindo)
	_pato.position = Vector2(SecaoFase3.X0 + 960.0, 290)
	await _apoio.quadros_fisica(20)
	# fim do aviso (BITE_WARN_TIME 54): faltando 6 quadros a boca ja esta quase escancarada
	_jacare.ciclo.force_state("mordida_aviso", 56)
	await _apoio.quadros_fisica(50)
	await _apoio.shot("22j_fase3_mordida")


func _esquiva_e_rabada() -> void:
	# esquiva: o pato pulou para o tronco vizinho e o bote passa por baixo dele
	_pato.corpo.player_state = "alive"
	_pato.corpo.invulnerability_timer = 0
	_pato.position = Vector2(SecaoFase3.X0 + 880.0, 290)
	_jacare.corpo.state = "mordida_aviso"
	_jacare.corpo.timer = 999
	_jacare.corpo.dir = 1
	_jacare.position = Vector2(SecaoFase3.X0 + 917.0, _jacare.corpo.surface())
	await _apoio.quadros_fisica(30)
	await _apoio.shot("22j0_fase3_esquiva_tronco_vizinho")
	# fase 2: a rabada (cauda erguida) e a onda correndo para o pato
	_pato.corpo.player_state = "alive"
	_pato.corpo.invulnerability_timer = 0
	_pato.position = Vector2(SecaoFase3.X0 + 1120.0, 290)
	_jacare.hp = 3
	_jacare.position = Vector2(SecaoFase3.X0 + 1000.0, _jacare.corpo.surface())
	_jacare.ciclo.force_state("rabada")
	await _apoio.quadros_fisica(12)
	await _apoio.shot("22j1_fase3_rabada_erguida")
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22j2_fase3_onda")
	_jacare.rabada.apagar_onda()


func _investida() -> void:
	# fase 3: investida pela superficie e o tonto no tronco
	_jacare.hp = 1
	_jacare.corpo.dir = -1
	_jacare.position = Vector2(SecaoFase3.X0 + 1262.0, _jacare.corpo.surface())
	_jacare.ciclo.force_state("investida", 999)
	await _apoio.quadros_fisica(6)
	await _apoio.shot("22j3_fase3_investida")
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22j4_fase3_tonto_no_tronco")
	_jacare.mordida.solta_tronco()
	_jacare.hp = 5


func _preso_no_tronco() -> void:
	# pulou fora: a boca crava na ponta do tronco (preso, estrelinhas): so os dentes ficam na
	# frente da madeira e o pato parado na ponta do tronco nao e coberto pela cabeca
	_jacare._hurt_until = -1
	_pato.corpo.player_state = "alive"
	_pato.position = Vector2(SecaoFase3.X0 + 842.0, 330)
	_pato.corpo.swim = "dive"
	_jacare.ciclo.force_state("preso", 999)
	await _apoio.quadros_fisica(10)
	await _apoio.shot("22k_fase3_preso_no_tronco")
	var tr_mordido: TroncoBoiando = _jacare.mordida.tronco
	_pato.corpo.swim = "none"
	_pato.position = Vector2(tr_mordido.get_rect().position.x + 36.0 if _jacare.corpo.dir == 1 else tr_mordido.get_rect().end.x - 36.0, 296)
	_pato.corpo.spdv = 0.0
	await _apoio.quadros_fisica(20)
	await _apoio.shot("22k0_fase3_pato_na_ponta_do_tronco_mordido")


func _derrota() -> void:
	_jacare.hp = 1
	_pato.corpo.player_state = "alive"  # (a mordida acima pode ter deixado o pato no recuo do dano)
	_pato.corpo.invulnerability_timer = 0
	_pato.corpo.spdh = 0.0
	_pato.position = Vector2(_jacare.position.x, _jacare.position.y - 22.0)
	_pato.corpo.spdv = 3.0
	await _apoio.quadros_fisica(30)
	await _apoio.shot("22k1_fase3_jacare_desmaiando")
	await _apoio.quadros_fisica(90)
	_pato.position = Vector2(_jacare.position.x + 4.0, _jacare.get_rect().position.y - 8.0)
	_pato.corpo.spdv = 0.0
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22k2_fase3_pato_no_jacare_desmaiado")
	# fim da fase3 (perto da placa de saida): a emenda com o comeco da fase4
	_pato.position = Vector2(SecaoFase3.X0 + 1528.0, 300)
	_pato.corpo.spdv = 0.0
	await _apoio.quadros_fisica(60)
	await _apoio.shot("22k3_fase3_fim_brejo")
