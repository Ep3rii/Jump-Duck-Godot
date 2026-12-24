class_name SecaoCameraSuave
extends RefCounted
## Rolagem suave (pedido do dono de 2026-12-24): a camera acelera e freia em vez de dar trancos, anda em
## pixels inteiros da tela e corta quando o pato reaparece longe.

const FASE := 1
## Maior mudanca de velocidade da camera entre dois quadros (px do mundo). Antes: ate 1,6 em X.
const TRANCO_MAX := 0.5

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste

var _velocidade := Vector2.ZERO
var _tranco := Vector2.ZERO


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar() -> void:
	_pixel_inteiro_da_tela()
	_mundo_nitido()
	_acelera_e_freia()
	_faixa_de_transicao()
	Game.play_level(FASE)
	await mundo.wait_level()
	mundo.parar_inimigos()
	Game.partida.debug_invincible = true
	await _andar_virar_pular_e_olhar()
	await _corta_quando_reaparece_longe()
	await _liga_e_desliga_com_a_janela()
	Game.partida.debug_invincible = false
	Game.go_to_menu()
	await mundo.wait_room("menu")
	verifica.check(arvore.root.snap_2d_transforms_to_pixel, "fora das fases o encaixe do Godot volta")


func _pixel_inteiro_da_tela() -> void:
	print("-- camera: encaixe nos pixels da tela")
	var certos := true
	for escala: float in [2.4, 3.2, 4.0, 4.8]:  # 720p, 900p, 1080p e 1440p com o zoom de 0,8
		for i in 200:
			var pos := Vector2(1000.0 + i * 0.37, 300.0 + i * 0.11)
			var preso := GradeDaTela.encaixar(pos, escala, Vector2.ZERO)
			var na_tela := preso * escala
			certos = certos and (na_tela - na_tela.round()).length() < 0.01 and pos.x - preso.x < 1.0 / escala + 0.01
	verifica.check(certos, "em qualquer janela ela para num pixel inteiro da tela")
	verifica.check(GradeDaTela.encaixar(Vector2(101.0, 50.0), 2.4, Vector2(101.0, 50.0)) == Vector2(101.0, 50.0),
		"e nao passa da borda da arena nem da sala")


func _mundo_nitido() -> void:
	print("-- camera: a fase nao flica em janela de tamanho quebrado")
	verifica.check(MundoNitido.px_do_desenho(4.0) == 4.0 and MundoNitido.px_do_desenho(8.0) == 8.0,
		"em 1080p e 4K a fase e desenhada direto na janela")
	var inteiros := true
	for fator in range(1, 11):  # a tela do jogo cresce por fatores inteiros, e a camera multiplica por 0,8
		var na_janela := fator * 0.8
		var desenho := MundoNitido.px_do_desenho(na_janela)
		inteiros = inteiros and desenho == roundf(desenho) and desenho >= na_janela and desenho < na_janela + 2.0
	verifica.check(inteiros, "nas outras cada pixel do mundo ocupa um numero inteiro de pixels do desenho")
	var maior_erro := 0.0
	for i in 200:
		var exato := Vector2(100.0 + i * 0.037, 50.0 + i * 0.011)
		var canto := GradeDaTela.encaixar(exato, 4.0, Vector2.ZERO)
		maior_erro = maxf(maior_erro, (canto + MundoNitido.sobra_do_encaixe(canto, exato, 4.0) - exato).length())
	verifica.check(maior_erro < 0.002, "e a camera anda sem degraus: a sobra do encaixe volta (%s px)" % maior_erro)


func _acelera_e_freia() -> void:
	print("-- camera: acelera e freia")
	var seguidor := _novo_seguidor()
	seguidor.pular_para(Vector2(100, 100))
	var passos: Array[float] = []
	for i in 240:
		var antes := seguidor.posicao().x
		seguidor.seguir(Vector2(140, 100))
		passos.append(seguidor.posicao().x - antes)
	verifica.check(passos[0] < passos[1] and passos[-1] < 0.01 and passos.min() >= 0.0 and absf(seguidor.posicao().x - 140.0) < 0.1,
		"sai devagar, chega devagar e nao passa do alvo")


func _novo_seguidor() -> SeguidorSuave:
	var camera := preload("res://scripts/nucleo/camera.gd")
	return SeguidorSuave.new(camera.RITMO_NO_CENTRO, camera.RITMO_NA_BORDA, camera.FAIXA, camera.AMORTECE)


func _faixa_de_transicao() -> void:
	print("-- camera: faixa de transicao")
	var perto := _parte_andada(Vector2(6, 6))
	var meio := _parte_andada(Vector2(20, 20))
	var longe := _parte_andada(Vector2(60, 60))
	verifica.check(perto.x < 0.35 and perto.y < 0.35, "um passinho quase nao puxa a tela (%s do caminho em 10 quadros)" % perto)
	verifica.check(perto.x < meio.x and meio.x < longe.x and perto.y < meio.y and meio.y < longe.y,
		"e a forca cresce aos poucos ate a borda da faixa")
	var seguidor := _novo_seguidor()
	var alvo := Vector2.ZERO
	for i in 200:
		alvo += Vector2(2.0, 6.0)  # andando e caindo
		seguidor.seguir(alvo)
	var atraso := alvo - seguidor.posicao()
	verifica.check(atraso.x < 40.0 and atraso.y < 70.0, "e o pato nao foge do centro da tela (%s px)" % atraso)


## Fracao da distancia que a camera anda em 10 quadros.
func _parte_andada(distancia: Vector2) -> Vector2:
	var seguidor := _novo_seguidor()
	for i in 10:
		seguidor.seguir(distancia)
	return seguidor.posicao() / distancia


func _andar_virar_pular_e_olhar() -> void:
	print("-- camera: andando, virando, pulando e olhando")
	mundo.reset_player((arvore.get_nodes_in_group("checkpoint")[1] as Node2D).position)
	await comandos.frames(60)
	_tranco = Vector2.ZERO
	_velocidade = Vector2.ZERO
	comandos.key_event(KEY_RIGHT, true)
	await _medir(40)
	comandos.key_event(KEY_SPACE, true)
	await _medir(12)
	comandos.key_event(KEY_SPACE, false)
	await _medir(30)
	comandos.key_event(KEY_RIGHT, false)
	comandos.key_event(KEY_LEFT, true)
	await _medir(30)
	comandos.key_event(KEY_LEFT, false)
	await _medir(40)
	comandos.key_event(KEY_DOWN, true)
	await _medir(60)
	comandos.key_event(KEY_DOWN, false)
	await _medir(40)
	verifica.check(_tranco.x <= TRANCO_MAX and _tranco.y <= TRANCO_MAX, "nenhum tranco (maior mudanca de passo: %s px)" % _tranco)


func _medir(quadros: int) -> void:
	# antes do encaixe: sem janela a tela tem 1 px por pixel, e o arredondamento esconderia o movimento
	var camera := arvore.root.get_camera_2d()
	for i in quadros:
		var antes: Vector2 = camera._ultimo_mostra
		await comandos.frames(1)
		var agora: Vector2 = camera._ultimo_mostra - antes
		_tranco = _tranco.max((agora - _velocidade).abs())
		_velocidade = agora


func _corta_quando_reaparece_longe() -> void:
	print("-- camera: corta quando o pato reaparece longe")
	var longe: Node2D = arvore.get_nodes_in_group("checkpoint")[-1]
	mundo.reset_player(longe.position)
	await comandos.frames(2)
	var meio := Game.sala.cam_pos + Game.sala.view_size * 0.5
	verifica.check(absf(meio.x - mundo.player().position.x) < 12.0, "em 2 quadros ja mostra o pato (%.0f px)" % absf(meio.x - mundo.player().position.x))
	var parada := Game.sala.cam_pos
	await comandos.frames(20)
	verifica.check(parada.distance_to(Game.sala.cam_pos) < 3.0, "e nao varre a fase ate la")


func _liga_e_desliga_com_a_janela() -> void:
	print("-- camera: a imagem a parte acompanha a janela")
	var nitido: MundoNitido = arvore.root.get_camera_2d()._nitido
	var pelicula: PeliculaLuz = arvore.get_first_node_in_group("pelicula_luz")
	var tamanho := arvore.root.size
	arvore.root.size = Vector2i(1280, 720)
	await comandos.frames(2)
	verifica.check(nitido.ligado() and nitido.px_por_mundo() == 4.0 and pelicula.custom_viewport != arvore.root and pelicula.custom_viewport != null,
		"em 1280x720 liga, e a pelicula de luz vai junto")
	var seguem_a_camera := arvore.root.find_children("*", "CanvasLayer", true, false).filter(
		func(camada: CanvasLayer) -> bool: return camada.follow_viewport_enabled)
	verifica.check(not seguem_a_camera.is_empty() and seguem_a_camera.all(
		func(camada: CanvasLayer) -> bool: return camada.custom_viewport == pelicula.custom_viewport),
		"e o balao das placas tambem: na janela ele sumiria com o mundo")
	arvore.root.size = Vector2i(1920, 1080)
	await comandos.frames(2)
	verifica.check(not nitido.ligado() and pelicula.custom_viewport == arvore.root, "em 1920x1080 desliga")
	arvore.root.size = tamanho
	await comandos.frames(2)
