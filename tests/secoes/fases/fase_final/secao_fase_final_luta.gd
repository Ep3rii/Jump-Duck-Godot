class_name SecaoFaseFinalLuta
extends RefCounted
## Fase final: comeco da luta, pato fora da arena, ciclo de ataques, mergulho e investida.

const Solids := preload("res://scripts/nucleo/solids.gd")

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var _rei: Node2D
var _arena: ArenaChefe
var _entrada: PortaoArena
var _saida: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo


func rodar(rei: Node2D, arena: ArenaChefe, entrada: PortaoArena, saida: PortaoArena) -> void:
	_rei = rei
	_arena = arena
	_entrada = entrada
	_saida = saida
	await _comeco_da_luta()
	await _fora_da_arena_recomeca()
	await _ciclo_de_ataques()
	await _mergulho_e_investida()


func _comeco_da_luta() -> void:
	print("-- comeco da luta")
	mundo.reset_player(ArenaFinalTeste.ponto(248, 160))
	await comandos.frames(10)
	# a camera desliza ate o enquadramento da arena enquanto a grade desce (camera.gd)
	verifica.check(_arena.ciclo.fechada() and Game.sala.camera_limit.has_area(),
		"pato na arena: ela fecha e prende a camera (x=%.0f)" % Game.sala.cam_pos.x)
	verifica.check(_rei.corpo.state == "espera" and not _entrada.aberto() and not _saida.aberto(),
		"a grade desce na entrada e na saida antes da luta")
	for i in 80:
		if _rei.corpo.state != "espera":
			break
		await comandos.frames(1)
	verifica.check(_rei.corpo.state != "espera" and _entrada.fechado() and _saida.fechado() and _rei.hp == 10,
		"grade fechada: a luta comeca (sem barra de vida no HUD)")
	# a arena (576 px) e mais larga que a tela: a camera fica presa dentro dela e anda com o pato
	verifica.check(Game.sala.cam_pos.x >= _arena.retangulo.position.x and Game.sala.cam_pos.x + Game.sala.view_size.x <= _arena.retangulo.end.x,
		"barreira fechada: camera ja presa na arena (x=%.0f)" % Game.sala.cam_pos.x)


func _fora_da_arena_recomeca() -> void:
	print("-- pato fora da arena: tudo volta ao comeco")
	mundo.reset_player(ArenaFinalTeste.ponto(32, 160))
	await comandos.frames(3)
	verifica.check(_arena.ciclo.estado == "aberta" and _rei.corpo.state == "espera" and _rei.hp == 10
		and not Game.sala.camera_limit.has_area() and _entrada.aberto(),
		"reaparecer fora reabre a arena e reinicia o gaviao")
	mundo.reset_player(ArenaFinalTeste.ponto(248, 160))
	for i in 90:
		if _rei.corpo.state != "espera":
			break
		await comandos.frames(1)
	verifica.check(_rei.corpo.state != "espera" and _arena.ciclo.estado == "luta", "entrando de novo a luta recomeca")


func _ciclo_de_ataques() -> void:
	print("-- ciclo de ataques sozinho")
	Game.partida.debug_invincible = true
	var seen := {}
	for i in 2000:
		await comandos.frames(1)
		seen[_rei.corpo.state] = true
		if _rei.corpo.state == "atordoado":
			break
	Game.partida.debug_invincible = false
	verifica.check(seen.has("aviso") and seen.has("mergulho") and seen.has("subida") and seen.has("preparar")
		and seen.has("carga_aviso") and seen.has("investida") and seen.has("atordoado"),
		"mergulhos, investida e atordoado (%s)" % [seen.keys()])
	# gaviao maior: o centro para a 26 px da parede (208 + 26 / 496 - 26), cauda e bico fora da grade
	# (a caixa de reserva, no chao junto da grade da saida, tambem segura a investida)
	var c3: Caixa = mundo.node("Itens/Caixa3")
	verifica.check(absf(_rei.position.x - (234.0 + ArenaFinalTeste.OX)) < 2.0 or absf(_rei.position.x - (470.0 + ArenaFinalTeste.OX)) < 2.0
		or (_rei.position.x < c3.position.x and c3.position.x - _rei.position.x <= 20.0 and c3.position.y == 160.0 + ArenaFinalTeste.OY),
		"a investida termina batendo numa parede ou na caixa de reserva (x=%.0f)" % _rei.position.x)
	await comandos.frames(1)
	verifica.check(_rei.position.y == 152.0 + ArenaFinalTeste.OY and not _rei.harmful() and _rei.stompable, "atordoado no chao: nao machuca e pode ser pisado")


func _mergulho_e_investida() -> void:
	print("-- mergulho e investida acertam o pato")
	# x=310: o mergulho do gaviao grande (32 px de largura) a 300 raspa o ressalto 240..288
	mundo.reset_player(ArenaFinalTeste.ponto(310, 160))
	_rei.position = ArenaFinalTeste.ponto(310, 66)
	_rei.ciclo.force_state("aviso", 1)
	await comandos.frames(60)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "mergulho acerta o pato parado")
	# o meio-bloco 240..288 (topo 112) e fino, de mao unica: o bico do mergulho atravessa
	_rei.corpo.vel = Vector2(0, 4)
	_rei.corpo.merg_t = 18.0
	var ponta: Rect2 = TiraGaviao.ponta_quadro(_rei.mergulho.quadro_mergulho())
	if ponta.has_area():
		_rei.corpo.dir = 1
		var nx := 264.0 + ArenaFinalTeste.OX - roundf(ponta.get_center().x)
		var snap_g := Solids.snapshot(arvore)
		var y_toca := 112.0 + ArenaFinalTeste.OY - ponta.position.y - ponta.size.y
		verifica.check(not _rei.mergulho.bico_bate(snap_g, Vector2(nx, y_toca + 1.0)) and not _rei.mergulho.bico_bate(snap_g, Vector2(nx, y_toca + 6.0)),
			"o bico do mergulho atravessa o meio-bloco (degrau fino)")
		var fino_ok := true
		for cx in [15, 16, 17, 28, 29, 30, 41, 42, 43]:  # meio-blocos da arena (colunas a partir de OX)
			var cel := Vector2i(cx + int(ArenaFinalTeste.OX / 16.0), 7 + int(ArenaFinalTeste.OY / 16.0))
			fino_ok = fino_ok and (mundo.node("Terreno") as TileMapLayer).get_cell_atlas_coords(cel).y == 10
		verifica.check(fino_ok, "as plataformas da arena viraram meio-blocos (degraus finos, linha 10 do tileset)")
	mundo.reset_player(ArenaFinalTeste.ponto(370, 160))
	_rei.position = ArenaFinalTeste.ponto(234, 151)
	_rei.corpo.dir = 1
	_rei.ciclo.force_state("carga_aviso", 1)
	await comandos.frames(60)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "investida acerta o pato no chao")
	mundo.reset_player(ArenaFinalTeste.ponto(248, 112))  # em cima do ressalto
	_rei.position = ArenaFinalTeste.ponto(234, 151)
	_rei.corpo.dir = 1
	_rei.ciclo.force_state("carga_aviso", 1)
	for i in 240:  # a arena aberta e larga: a investida demora mais ate a barreira do outro lado
		if _rei.corpo.state == "atordoado":
			break
		await comandos.frames(1)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives, "no ressalto a investida passa por baixo")
	verifica.check(_rei.corpo.state == "atordoado", "e ele bate na barreira do outro lado")
