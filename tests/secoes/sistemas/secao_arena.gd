class_name SecaoArena
extends RefCounted
## Arena de chefe (arena_chefe.gd) com um chefe de mentira: fecha, prende a camera,
## reinicia e libera; e a arena estreita.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _chefe: Node2D
var _arena: ArenaChefe
var _entrada: PortaoArena
var _saida: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre


func rodar() -> void:
	await _arena_comeca_aberta()
	await _fecha_e_prende_a_camera()
	await _camera_desliza()
	await _reaparece_fora()
	await _chefe_derrotado()
	await _reaparece_depois_da_vitoria()
	await _arena_estreita()


func _arena_comeca_aberta() -> void:
	print("-- arena de chefe (arena_chefe.gd): fecha, prende a camera, reinicia e libera")
	Game.estado.game_state = "playing"
	Game.room_goto(ListaFases.LABORATORIO)
	await mundo.wait_level()
	var fox := arvore.current_scene.get_node_or_null("Entidades/Raposa1")
	if fox != null:
		fox.queue_free()
	_chefe = _chefe_falso()
	arvore.current_scene.add_child(_chefe)
	_arena = preload("res://scenes/arena_chefe.tscn").instantiate()
	# arena do tamanho da tela das fases (camera.gd: 480x270 desde 2026-12-13), no fundo do lab
	var tela: Vector2 = preload("res://scripts/nucleo/camera.gd").view_size()
	_arena.retangulo = Rect2(Vector2(16, 360.0 - tela.y), tela)
	_arena.tipo_portao = "torre"
	_arena.portoes_entrada = PackedVector2Array([Vector2(16, 336)])
	_arena.portoes_saida = PackedVector2Array([Vector2(16.0 + tela.x - 16.0, 336)])
	_arena.chefe = _chefe.get_path()
	_arena.espera_saida = 10
	mundo.reset_player(Vector2(600, 288))  # fora da arena
	arvore.current_scene.add_child(_arena)
	await comandos.frames(3)
	_entrada = _arena.portoes.entrada[0]
	_saida = _arena.portoes.saida[0]
	verifica.check(_arena.ciclo.estado == "aberta" and not _entrada.is_in_group("solid") and not Game.sala.camera_limit.has_area(),
		"arena comeca aberta, portoes nao solidos e camera livre")


func _fecha_e_prende_a_camera() -> void:
	mundo.reset_player(Vector2(70, 336))
	await comandos.frames(2)
	verifica.check(_arena.ciclo.estado == "fechando" and Game.sala.camera_limit == _arena.retangulo and Game.sala.arena_chefe == _arena,
		"pato inteiro dentro: a arena fecha e prende a camera (%s)" % _arena.ciclo.estado)
	verifica.check(_entrada.is_in_group("solid") and Solids.hits(Solids.snapshot(arvore), Rect2(20, 300, 4, 4)),
		"portao fechando ja e solido")
	verifica.check(_entrada.get_rect() == Rect2(16, 288, 16, 47),
		"caixa do portao da torre = desenho (sem a linha vazia de baixo): %s" % [_entrada.get_rect()])
	var pf := PortaoArena.new("fazenda", Vector2(0, 100))
	verifica.check(pf.get_rect() == Rect2(0, 56, 16, 44),
		"caixa do portao da fazenda sem os juncos do topo: %s" % [pf.get_rect()])
	pf.free()


func _camera_desliza() -> void:
	# fechamento natural: a camera desliza e o que aparece de fora so diminui
	var fora_antes := INF
	var so_diminui := true
	var passo_max := 0.0
	var cam_antes := Game.sala.cam_pos
	var r: Rect2 = _arena.retangulo
	var tela := Game.sala.view_size
	for i in 32:
		await comandos.frames(1)
		var c := Game.sala.cam_pos
		var fora := maxf(0.0, r.position.x - c.x) + maxf(0.0, c.x + tela.x - r.end.x)
		fora += maxf(0.0, r.position.y - c.y) + maxf(0.0, c.y + tela.y - r.end.y)
		so_diminui = so_diminui and fora <= fora_antes + 0.01
		passo_max = maxf(passo_max, (c - cam_antes).length())
		fora_antes = fora
		cam_antes = c
	verifica.check(so_diminui and passo_max < 24.0,
		"camera desliza ao fechar sem mostrar mais do que mostrava (maior passo %.0f px)" % passo_max)
	verifica.check(Game.sala.cam_pos == r.position, "fim do deslize: camera presa ao retangulo (%s)" % [Game.sala.cam_pos])
	await comandos.frames(8)
	verifica.check(_arena.ciclo.estado == "luta" and _entrada.fechado() and _saida.fechado() and _chefe.comecou == 1,
		"portoes fechados (16 quadros) e o chefe avisado")
	await comandos.hold(KEY_LEFT, 60)
	verifica.check(mundo.player().position.x >= 40.0, "o portao da entrada segura o pato (x=%.0f)" % mundo.player().position.x)
	var preso := true
	for i in 30:
		await comandos.frames(1)
		preso = preso and Game.sala.cam_pos.x >= r.position.x and Game.sala.cam_pos.x + tela.x <= r.end.x \
			and Game.sala.cam_pos.y >= r.position.y
	verifica.check(preso, "a camera nunca mostra nada fora da arena")


func _reaparece_fora() -> void:
	print("-- arena: pato reaparece fora (checkpoint) -> tudo volta ao estado de antes")
	mundo.reset_player(Vector2(504, 288))
	await comandos.frames(2)
	verifica.check(_arena.ciclo.estado == "aberta" and _entrada.aberto() and _saida.aberto() and not _entrada.is_in_group("solid"),
		"portoes abertos na hora")
	verifica.check(not Game.sala.camera_limit.has_area() and _chefe.reiniciou == 1, "camera solta e chefe.reiniciar_luta()")


func _chefe_derrotado() -> void:
	print("-- arena: chefe derrotado -> saida abre e a camera volta suave")
	mundo.reset_player(Vector2(70, 336))
	await comandos.frames(45)
	verifica.check(_arena.ciclo.estado == "luta" and _chefe.comecou == 2, "fecha de novo ao voltar")
	mundo.reset_player(Vector2(360, 336))
	await comandos.frames(5)
	_chefe.hp = 0
	await comandos.frames(2)
	verifica.check(_arena.ciclo.estado == "vencida", "chefe com hp 0: arena vencida")
	var xs: Array = []
	for i in 120:
		await comandos.frames(1)
		if _arena.ciclo.estado == "liberada" or xs.size() > 0:
			xs.append(Game.sala.cam_pos.x)
		if xs.size() > 60:
			break
	verifica.check(_saida.aberto() and not _saida.is_in_group("solid") and _entrada.fechado(),
		"a saida abre (animacao reversa) e a entrada continua fechada")
	verifica.check(not Game.sala.camera_limit.has_area() and Game.sala.arena_chefe == null, "camera solta")
	var salto := 0.0
	for i in range(1, xs.size()):
		salto = maxf(salto, absf(xs[i] - xs[i - 1]))
	await comandos.frames(60)  # perto do centro a camera se acomoda devagar (faixa de transicao)
	# (no fim ela segue o pato em x=360 de novo: 122 com a tela de 480 px, menos o encaixe na tela)
	verifica.check(xs.size() > 40 and salto <= 8.0 and absf(Game.sala.cam_pos.x - 122.0) <= 1.25,
		"transicao suave (maior passo %.0f px, fim x=%s)" % [salto, Game.sala.cam_pos.x])


func _reaparece_depois_da_vitoria() -> void:
	print("-- arena: depois da vitoria o pato reaparece do lado de fora da entrada -> ela abre")
	mundo.reset_player(Vector2(4, 336))  # checkpoint antes da arena (respawn)
	await comandos.frames(2)
	verifica.check(_entrada.aberto() and not _entrada.is_in_group("solid"), "a entrada abre na hora: o pato nao fica preso")
	_arena.queue_free()
	_chefe.queue_free()
	await comandos.frames(1)


func _arena_estreita() -> void:
	print("-- arena estreita (352 px): respawn colado/acima da arena e morte depois da vitoria")
	var chefe2 := _chefe_falso()
	arvore.current_scene.add_child(chefe2)
	var arena2: ArenaChefe = preload("res://scenes/arena_chefe.tscn").instantiate()
	arena2.retangulo = Rect2(32, 144, 352, 216)
	arena2.tipo_portao = "torre"
	arena2.portoes_entrada = PackedVector2Array([Vector2(368, 336)])
	arena2.portoes_saida = PackedVector2Array([Vector2(32, 336)])
	arena2.chefe = chefe2.get_path()
	arena2.espera_saida = 60
	mundo.reset_player(Vector2(200, 336))
	arvore.current_scene.add_child(arena2)
	await comandos.frames(45)
	var centrada := arena2.retangulo.get_center().x - Game.sala.view_size.x * 0.5
	verifica.check(arena2.ciclo.estado == "luta" and Game.sala.cam_pos.x == centrada,
		"arena estreita fecha com a camera centrada (x=%s)" % Game.sala.cam_pos.x)
	verifica.check(arena2.cortina.visible, "a sobra da tela vira parede (cortina) com a arena estreita fechada")
	mundo.reset_player(Vector2(200, 120))  # checkpoint logo acima da arena: teleporte para fora
	await comandos.frames(2)
	verifica.check(arena2.ciclo.estado == "aberta" and chefe2.reiniciou == 1 and not arena2.cortina.visible,
		"respawn colado na arena (acima dela) reinicia a luta (%s)" % arena2.ciclo.estado)
	mundo.reset_player(Vector2(200, 336))
	await comandos.frames(45)
	verifica.check(arena2.ciclo.estado == "luta", "fecha de novo")
	chefe2.hp = 0
	await comandos.frames(2)
	verifica.check(arena2.ciclo.estado == "vencida", "vencida")
	mundo.reset_player(Vector2(504, 288))  # morreu e reapareceu fora antes da saida abrir
	await comandos.frames(2)
	var tudo_aberto := true
	for g: Node2D in arena2.portoes.entrada + arena2.portoes.saida:
		tudo_aberto = tudo_aberto and g.aberto() and not g.is_in_group("solid")
	verifica.check(arena2.ciclo.estado == "liberada" and tudo_aberto and not Game.sala.camera_limit.has_area(),
		"morte depois da vitoria: entrada e saida abrem e a camera solta (%s)" % arena2.ciclo.estado)
	arena2.queue_free()
	chefe2.queue_free()
	await comandos.frames(1)


## Chefe de mentira para a arena (so o contrato que arena_chefe.gd usa).
func _chefe_falso() -> Node2D:
	var gs := GDScript.new()
	gs.source_code = "extends Node2D\nsignal defeated\nvar hp := 3\nvar comecou := 0\nvar reiniciou := 0\n" \
		+ "func comecar_luta(_arena) -> void:\n\tcomecou += 1\n" \
		+ "func reiniciar_luta() -> void:\n\treiniciou += 1\n"
	gs.reload()
	var n := Node2D.new()
	n.set_script(gs)
	n.name = "ChefeFalso"
	return n
