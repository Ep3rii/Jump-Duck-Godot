class_name SecaoFase3
extends RefCounted
## Fase 4 do jogo (id fase3): arena do mini-chefe jacare, troncos, salto e mordida.
## O caminho ate a arena fica em SecaoFase3Caminho; a mordida presa no tronco, os pisoes e a saida, em
## SecaoFase3Derrota.

## Quanto a arena andou para a direita quando a fase cresceu (2026-12-21); a luta e a mesma, entao as
## posicoes dos testes dela continuam as antigas, somadas a isto.
const X0 := 7552.0
const COLUNAS := 472

var arvore: SceneTree
var verifica: VerificacaoTeste
var comandos: ComandosTeste
var mundo: MundoTeste
var torre: ConferenciaTorreTeste
var _caminho: SecaoFase3Caminho
var _derrota: SecaoFase3Derrota
var _fases: SecaoFase3FasesDeVida
var _jacare: Node2D
var _arena: ArenaChefe
var _portao_entrada: PortaoArena


func _init(contexto: ContextoTeste) -> void:
	arvore = contexto.arvore
	verifica = contexto.verifica
	comandos = contexto.comandos
	mundo = contexto.mundo
	torre = contexto.torre
	_caminho = SecaoFase3Caminho.new(contexto)
	_derrota = SecaoFase3Derrota.new(contexto)
	_fases = SecaoFase3FasesDeVida.new(contexto)


func rodar() -> void:
	_fase_carregada()
	await _caminho.rodar()
	await _arena_do_jacare()
	_lago_de_portao_a_portao()
	await _entrada_fecha_a_arena()
	await _ciclo_sozinho()
	await _salto_errado_nao_abre()
	await _troncos_boiando()
	await _pisao_so_na_abertura()
	await _sem_canto_seguro()
	await _fases.rodar(_jacare)
	await _derrota.rodar(_jacare, _arena, _portao_entrada)


func _fase_carregada() -> void:
	print("-- fase 3 (mini-chefe jacare)")
	verifica.check(Game.estado.current_level_name == "fase3" and Game.partida.total_collectibles == 7, "fase 4 carregada com 7 flores")
	verifica.check(mundo.flores_debaixo_dagua() == 0, "nenhuma flor no fundo dos lagos")
	verifica.check(mundo.node("Fundo").tema == TemasFundo.Tema.BREJO_FUNDO and mundo.node("Fundo").has_node("Torre"),
		"fase 4: brejo fundo, torre perto")
	verifica.check((mundo.node("Ambiente") as Ambiente).tipo == TipoAmbiente.Tipo.BREJO, "a arena do jacare e brejo (vaga-lumes, nevoa)")
	var troncos := arvore.get_nodes_in_group("tronco_boiando").filter(func(t: Node) -> bool: return t.name.begins_with("TroncoArena"))
	verifica.check(troncos.size() == 5 and troncos.all(func(t: Node) -> bool: return t.tiles_w == 2),
		"cinco troncos pequenos (2 blocos) boiando na arena")
	verifica.check(not mundo.node("Fundo").has_node("Celeiro"),
		"pantano do jacare sem celeiro de fundo (ele boiaria atras da agua)")
	verifica.check(mundo.node("Luz").ambiente() != Color.WHITE and mundo.node("Luz").get_child(0).visible,
		"entardecer: a cena ganha o tom da hora")


func _arena_do_jacare() -> void:
	_jacare = mundo.node("Entidades/JacareGigante")
	_arena = mundo.node("Mecanicas/ArenaChefe")
	for inimigo: Node2D in arvore.get_nodes_in_group("enemy").filter(func(e: Node) -> bool: return e != _jacare):
		inimigo.set_physics_process(false)
		inimigo.position = Vector2(-500, 0)
	await comandos.frames(5)
	verifica.check(_arena != null and _arena.portoes_invisiveis and _arena.portoes.entrada.size() == 1 and _arena.portoes.saida.size() == 1,
		"arena do jacare com barreira invisivel na entrada e na saida")
	verifica.check(_arena.retangulo.size.y >= 216.0 and _arena.retangulo.end.y == 416.0,
		"arena da altura da tela, encostada no fundo da sala")
	# pedido 2026-12-13: arena maior (512 px; a camera anda dentro dela) e simetrica
	var meio: float = _arena.retangulo.get_center().x
	verifica.check(_arena.retangulo.size.x == 512.0, "arena do jacare maior: 512 px (%s)" % [_arena.retangulo])
	verifica.check(is_equal_approx(_arena.portoes_entrada[0].x + 8.0 - meio, meio - (_arena.portoes_saida[0].x + 8.0))
		and is_equal_approx(_jacare.corpo.water.get_rect().get_center().x, meio),
		"portoes e lago espelhados em volta do meio da arena")
	verifica.check(not _arena.retangulo.grow(64.0).has_point(mundo.node("Itens/Checkpoint6").position),
		"checkpoint antes da arena, com folga da margem de deteccao (o pato reaparece fora dela)")
	verifica.check(_jacare.corpo.state == "espera" and _arena.ciclo.estado == "aberta" and not Game.sala.camera_limit.has_area(),
		"chefe espera e a arena esta aberta")


func _lago_de_portao_a_portao() -> void:
	# o lago vai de portao a portao (sem canto seco): o corpo do chefe nunca entra num portao
	# (senao o portao espera para sempre), mas colado no portao o pato continua ao alcance
	var nado: Rect2 = _jacare.corpo.water.get_rect()
	verifica.check(nado == Rect2(X0 + 816.0, 304, 480, 80), "lago de portao a portao (%s)" % [nado])
	for cel in [51, 52, 79, 80].map(func(c: int) -> Vector2i: return Vector2i(COLUNAS + c, 19)):
		verifica.check((mundo.node("Terreno") as TileMapLayer).get_cell_source_id(cel) == -1, "sem canto seco no lago (celula %s vazia)" % [cel])
	var mais_esq: float = _jacare.corpo.clamp_x(nado.position.x) - _jacare.corpo.HALF_W
	var mais_dir: float = _jacare.corpo.clamp_x(nado.end.x) + _jacare.corpo.HALF_W
	for g in _arena.portoes.entrada + _arena.portoes.saida:
		verifica.check(mais_dir <= g.get_rect().position.x or mais_esq >= g.get_rect().end.x,
			"o corpo do chefe nunca entra no portao em x=%.0f" % g.position.x)
	# sem barranco de terra sobre os portoes: a arena fica aberta no visual
	var terreno: TileMapLayer = mundo.node("Terreno")
	var sem_barranco := true
	for col in [50, 51, 80, 81]:
		for lin in 16:
			sem_barranco = sem_barranco and terreno.get_cell_source_id(Vector2i(COLUNAS + col, lin)) == -1
	verifica.check(sem_barranco, "sem barrancos de terra sobre a entrada e a saida")
	verifica.check(mundo.node("Decoracao/JuncoBarrancoEntrada") != null and mundo.node("Decoracao/JuncoBarrancoSaida") != null,
		"juncos ao pe dos barrancos da entrada e da saida")


func _entrada_fecha_a_arena() -> void:
	# entrar pela entrada fecha a arena atras do pato; a camera so mostra a lagoa
	mundo.reset_player(Vector2(X0 + 838.0, 304))
	await comandos.frames(3)
	verifica.check(_arena.ciclo.fechada() and Game.sala.camera_limit == _arena.retangulo, "pato passou da entrada: arena fecha")
	await comandos.frames(45)
	_portao_entrada = _arena.portoes.entrada[0]
	verifica.check(_portao_entrada.fechado() and _portao_entrada.is_in_group("solid") and not _arena.portoes.saida[0].aberto(),
		"portao da entrada fechado e solido; saida fechada")
	verifica.check(_portao_entrada.invisivel and _portao_entrada.get_rect().position.y <= _arena.retangulo.position.y - 32.0,
		"a barreira e invisivel e alta (ninguem pula por cima): %s" % [_portao_entrada.get_rect()])
	var x_ent := mundo.player().position.x
	await comandos.hold(KEY_LEFT, 40)
	verifica.check(mundo.player().position.x >= _portao_entrada.get_rect().end.x + 6.0, "a barreira invisivel segura o pato (x=%.0f)" % mundo.player().position.x)
	verifica.check(Game.sala.cam_pos.x >= _arena.retangulo.position.x and Game.sala.cam_pos.x + Game.sala.view_size.x <= _arena.retangulo.end.x,
		"camera nao mostra nada fora da arena (x=%.0f)" % Game.sala.cam_pos.x)
	verifica.check(_jacare.corpo.state != "espera" and Game.partida.boss_hp == 5, "portoes fechados: chefe acorda (%s)" % _jacare.corpo.state)
	verifica.check(_jacare.corpo.dano() == 0, "chefe inteiro, sem marcas de dano")


func _ciclo_sozinho() -> void:
	# ciclo completo sozinho (pato invencivel nadando longe da ponta do tronco: o bote crava)
	Game.partida.debug_invincible = true
	mundo.reset_player(Vector2(X0 + 842.0, 310))
	var seen := {}
	for i in 1500:
		await comandos.frames(1)
		seen[_jacare.corpo.state] = true
		if seen.has("preso"):
			break
	Game.partida.debug_invincible = false
	verifica.check(seen.has("aviso") and seen.has("salto") and seen.has("mordida_aviso")
		and seen.has("mordida") and seen.has("preso") and not seen.has("dor"),
		"ciclo: bolhas, salto, aviso do bote e mordida presa no tronco (%s)" % [seen.keys()])
	var arte_j: Texture2D = load("res://scripts/nucleo/sprites.gd").art("chefe_jacare")
	verifica.check(arte_j != null and arte_j.get_width() == 88 * _jacare.desenho.QUADROS and arte_j.get_height() == 36 * 5
		and _jacare.desenho.QUADROS == 112, "arte nova do jacare: quadros de 88x36 (boca longa), 7 estados de 16 e 5 linhas de dano")


## Pedido 2026-12-13 (combate de verdade): o salto que erra NAO abre guarda; a abertura so vem
## da mordida que erra (preso) ou da investida que bate num tronco (tonto).
func _salto_errado_nao_abre() -> void:
	print("-- salto errado: segue o ciclo, sem abertura")
	mundo.reset_player(Vector2(X0 + 842.0, 310))
	_jacare.position = Vector2(X0 + 1100.0, _jacare.position.y)
	_jacare.corpo.target_x = X0 + 1100.0
	_jacare.corpo.leaps_left = 2
	_jacare.ciclo.force_state("aviso", 1)
	var vidas := Game.partida.player_lives
	var visto := {}
	var abriu := false
	for i in 140:
		await comandos.frames(1)
		visto[_jacare.corpo.state] = true
		abriu = abriu or _jacare.vida.pode_levar_golpe()
		if visto.has("salto") and _jacare.corpo.state == "nadando":
			break
	verifica.check(visto.has("salto") and not visto.has("tonto") and not abriu and Game.partida.player_lives == vidas,
		"salto que erra: sem tonto e sem abertura para o pisao (%s)" % [visto.keys()])
	verifica.check(_jacare.corpo.state == "nadando" and _jacare.corpo.leaps_left == 1,
		"ele volta a nadar para o proximo salto (%s, saltos %d)" % [_jacare.corpo.state, _jacare.corpo.leaps_left])


func _troncos_boiando() -> void:
	print("-- troncos boiando")
	var tronco: TroncoBoiando = mundo.node("Mecanicas/TroncoArena1")
	mundo.reset_player(Vector2(X0 + 880.0, 280))
	await comandos.frames(30)
	verifica.check(absf(mundo.player().position.y - (tronco.position.y - 6.0)) <= 2.0 and mundo.player().corpo.swim == "none",
		"o pato para em cima do tronco boiando (y=%.0f)" % mundo.player().position.y)
	verifica.check(tronco.afundado_px >= 1, "o tronco afunda um pouco com o pato em cima")
	# salto acerta quem esta no tronco (parado em cima dele: pousando, contaria como pisao)
	mundo.reset_player(Vector2(X0 + 880.0, 298))
	await comandos.frames(20)
	_jacare.position = Vector2(X0 + 880.0, _jacare.position.y)
	_jacare.corpo.target_x = X0 + 880.0
	_jacare.corpo.leaps_left = 1
	_jacare.ciclo.force_state("aviso", 1)
	await comandos.frames(80)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "salto do chefe acerta o pato no tronco")


func _pisao_so_na_abertura() -> void:
	print("-- pisao so vale nas aberturas (preso ou tonto)")
	mundo.reset_player(Vector2(X0 + 1000.0, 230))  # (no vao entre os troncos 2 e 3)
	_jacare.ciclo.force_state("mordida_aviso", 999)  # (vai para a ponta do tronco mais perto do pato)
	_jacare.position.y = _jacare.corpo.surface()
	await comandos.frames(2)
	verifica.check(not _jacare.vida.pode_levar_golpe() and not _jacare.stompable,
		"atacando (aviso do bote, na superficie) nao da para pisar")
	_jacare.hit(1)
	verifica.check(_jacare.hp == 5, "fora da abertura o golpe nao conta (hp %d)" % _jacare.hp)
	_jacare.ciclo.force_state("preso", 999)
	await comandos.frames(2)
	verifica.check(_jacare.vida.pode_levar_golpe() and _jacare.stompable, "preso no tronco: a abertura do pisao")
	_jacare.hp = 5
	Game.partida.boss_hp = 5
	_jacare._hurt_until = -1
	_jacare.ciclo.force_state("aviso", 999)
	_jacare.position.y = _jacare.corpo.surface() + _jacare.corpo.DEEP
	await comandos.frames(2)
	verifica.check(not _jacare.stompable and not _jacare.vida.pode_levar_golpe(), "submerso (bolhas) nao da para pisar")
	_jacare.hit(1)
	verifica.check(_jacare.hp == 5, "submerso o golpe nao conta")

	# mordida pega quem nada perto
	mundo.reset_player(Vector2(X0 + 1110.0, 310))
	_jacare.position = Vector2(X0 + 1080.0, _jacare.position.y)
	_jacare.corpo.dir = 1
	_jacare.ciclo.force_state("mordida_aviso", 5)
	await comandos.frames(30)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "mordida pega quem esta perto")


func _sem_canto_seguro() -> void:
	# sem canto seguro: colado no portao da entrada o salto (so vertical) ainda pega o pato
	mundo.reset_player(Vector2(X0 + 823.0, 310))
	_jacare.position = Vector2(_jacare.corpo.clamp_x(0.0), _jacare.position.y)
	_jacare.corpo.target_x = _jacare.position.x
	_jacare.corpo.leaps_left = 1
	_jacare.ciclo.force_state("aviso", 1)
	var x_salto: float = _jacare.position.x
	var so_vertical := true
	var saltou := false
	for i in 80:
		await comandos.frames(1)
		if _jacare.corpo.state == "salto":
			saltou = true
			so_vertical = so_vertical and _jacare.position.x == x_salto
		elif saltou:
			break  # caiu na agua: dali ele nada para a mordida
	verifica.check(saltou and so_vertical and x_salto == X0 + 850.0, "o salto no canto e so vertical (x=%.0f)" % _jacare.position.x)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "colado no portao da entrada o salto acerta o pato")
	# e colado no portao da saida a mordida normal (bote de 10 px) alcanca
	mundo.reset_player(Vector2(X0 + 1288.0, 310))
	_jacare.position = Vector2(X0 + 1242.0, _jacare.position.y)
	_jacare.corpo.dir = 1
	_jacare.ciclo.force_state("mordida_aviso", 1)
	await comandos.frames(30)
	verifica.check(Game.partida.player_lives == Game.partida.max_lives - 1, "colado no portao da saida a mordida acerta o pato")
