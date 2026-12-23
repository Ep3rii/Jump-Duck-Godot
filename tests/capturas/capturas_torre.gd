class_name CapturasTorre
extends RefCounted
## Capturas das Fases 7 (fase6.tscn, escadaria), 8 (fase7.tscn, vento) e 9 (fase8.tscn, poco).

var _apoio: ApoioCapturas
var _pato: Player


func _init(apoio: ApoioCapturas) -> void:
	_apoio = apoio


func tirar() -> void:
	await _escadaria()
	await _escadaria_subida()
	await _vento()
	await _poco()
	await _poco_alagado()
	await _poco_alto()


func _escadaria() -> void:
	# Fase 7 (fase6): a escadaria de escadas vai-e-volta
	await _apoio.abrir_sala("fase6")
	await _apoio.quadros_fisica(25)
	await _apoio.shot("22x_fase6_chegada")
	_pato = _apoio.pato()
	await _apoio.quadros_fisica(80)
	await _apoio.shot("22x1_fase6_salao_decorado")  # velas, caixotes, barril e estante no salao
	_pato.position = Vector2(300, 896 + SecaoFase6.Y0)
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22x2_fase6_decoracao_meio")
	_pato.position = Vector2(440, 256 + SecaoFase6.Y0)
	await _apoio.quadros_fisica(40)
	await _apoio.shot("22x3_fase6_decoracao_topo")
	_apoio.tirar_da_tela("ave")


func _escadaria_subida() -> void:
	# escadas vai-e-volta numa camada so: subindo o 1o lance e virando no patamar
	_pato.position = Vector2(520, 1216 + SecaoFase6.Y0)
	Input.action_press("right")
	await _apoio.quadros_fisica(20)
	Input.action_release("right")
	await _apoio.shot("22y_fase6_lance")
	_pato.position = Vector2(600, 1136 + SecaoFase6.Y0)
	Input.action_press("left")
	await _apoio.quadros_fisica(30)
	Input.action_release("left")
	await _apoio.shot("22z_fase6_virada_patamar")
	_pato.position = Vector2(592, 976 + SecaoFase6.Y0)  # em cima da pedra 1
	await _apoio.quadros_fisica(15)
	await _apoio.shot("23a_fase6_pedra_tremendo")
	_pato.position = Vector2(520, 256 + SecaoFase6.Y0)
	await _apoio.quadros_fisica(40)
	await _apoio.shot("23a1_fase6_topo_tapete")


func _vento() -> void:
	# Fase 8 (fase7): vento forte
	await _apoio.abrir_sala("fase7")
	await _apoio.quadros_fisica(110)
	await _apoio.shot("23b_fase7_inicio")
	_pato = _apoio.pato()
	_apoio.tirar_da_tela("ave")
	for lugar: Array in [[Vector2(328, 2704), "23c_fase7_alavanca"], [Vector2(488, 2160), "23c1_fase7_muralha"],
			[Vector2(440, 1712), "23c2_fase7_lua"], [Vector2(344, 1488), "23c3_fase7_cestos"],
			[Vector2(400, 992), "23c4_fase7_chamine"], [Vector2(760, 192), "23c5_fase7_salao_do_alto"]]:
		_pato.position = lugar[0]
		await _apoio.quadros_fisica(40)
		await _apoio.shot(lugar[1])


func _poco() -> void:
	await _apoio.abrir_sala("fase8")
	await _apoio.frames(30)
	await _apoio.shot("23d_fase8_inicio")
	_pato = _apoio.pato()
	_apoio.tirar_da_tela("ave")
	for lugar: Array in [[Vector2(640, 1904), "23e_fase8_baldes"], [Vector2(440, 1504), "23e1_fase8_roda"],
			[Vector2(480, 896), "23e2_fase8_poco"]]:
		_pato.position = lugar[0]
		await _apoio.quadros_fisica(40)
		await _apoio.shot(lugar[1])


func _poco_alagado() -> void:
	var poco := _apoio.no("Agua/AguaDoPoco") as AguaPoco
	_pato.position = Vector2(480, 2430)
	poco.set_active(true)
	while not poco.parado():
		await _apoio.quadros_fisica(1)
	_pato.position = Vector2(480, 2440)
	await _apoio.quadros_fisica(60)
	await _apoio.shot("23e3_fase8_galerias_alagadas")


func _poco_alto() -> void:
	# o alto: o Rei desce pela claraboia, provoca e some; musica tensa e camera no portao
	_pato.corpo.player_state = "alive"
	_pato.position = Vector2(264, 192)
	_pato.corpo.spdv = 0.0
	await _apoio.quadros_fisica(10)
	var rei_p := _apoio.no("Entidades/ReiPassagem")
	if rei_p.estado == "espera":
		rei_p._comeca(_pato)  # (garante a passagem na captura, como se o pato pisasse no gatilho)
	for i in 200:
		if rei_p.estado == "fala":
			break
		await _apoio.quadros_fisica(1)
	await _apoio.quadros_fisica(20)
	await _apoio.shot("23f0_fase8_rei_passa")
	for i in 400:
		if rei_p.estado == "fim":
			break
		await _apoio.quadros_fisica(1)
	await _apoio.quadros_fisica(40)
	_pato.position = Vector2(264, 192)
	await _apoio.frames(40)
	await _apoio.shot("23f_fase8_vao_final")
	_pato.position = Vector2(800, 192)
	await _apoio.quadros_fisica(40)
	await _apoio.shot("23f1_fase8_sala_da_saida")
