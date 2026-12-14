class_name MundoTeste
extends RefCounted
## Acesso a cena aberta e ao pato: nos por caminho, reposicionar o pato, esperar fase/sala
## abrir, concluir pela saida e tirar inimigos do caminho (para testar uma coisa de cada vez).
## Os testes sao a borda que dirige o jogo: o autoload Game e lido daqui, como no orquestrador.

var _arvore: SceneTree
var _verifica: VerificacaoTeste
var _comandos: ComandosTeste


func _init(arvore: SceneTree, verifica: VerificacaoTeste, comandos: ComandosTeste) -> void:
	_arvore = arvore
	_verifica = verifica
	_comandos = comandos


## No da cena atual; se nao existir, conta uma falha (em vez de so um erro no console).
func node(path: String) -> Node:
	var n := _arvore.current_scene.get_node_or_null(path)
	if n == null:
		_verifica.check(false, "no ausente: " + path)
	return n


func player() -> Player:
	return _arvore.get_first_node_in_group("player") as Player


func raposa() -> Node2D:
	return _arvore.get_first_node_in_group("raposa")


func reset_player(pos: Vector2) -> void:
	var p := player()
	p.position = pos
	p.corpo.spdh = 0.0
	p.corpo.spdv = 0.0
	p.corpo.fall_start_y = -1.0
	p.corpo.player_state = "alive"
	p.corpo.invulnerability_timer = 0
	p.corpo.pulos = 2
	Game.partida.invulnerability_remaining = 0
	Game.partida.player_lives = Game.partida.max_lives


func wait_level() -> void:
	for i in 180:
		await _comandos.frames(1)
		if Game.estado.in_level and not Game.estado.transitioning and player() != null:
			return
	_verifica.check(false, "tempo esgotado: a fase nao ficou ativa (sala %s)" % Game.sala.room)


## Encosta o pato na saida da fase e espera ele caminhar ate o portal e sumir (~3 s).
func concluir() -> void:
	var ex: Node2D = _arvore.get_first_node_in_group("exit")
	if ex == null:
		_verifica.check(false, "fase sem saida (grupo exit): %s" % Game.estado.current_level_name)
		return
	var portal: bool = "portal" in ex and ex.portal != ""
	var lado := -40.0 if ex.global_position.x > 72.0 else 40.0  # portal colado na parede esquerda
	reset_player(ex.global_position + Vector2(lado if portal else 0.0, 0.0))
	for i in 400:
		await _comandos.frames(1)
		if Game.estado.game_state == "complete":
			return
	_verifica.check(false, "tempo esgotado: o pato nao concluiu a fase pela saida (%s)" % Game.estado.game_state)


func wait_room(room_name: String) -> void:
	for i in 180:
		await _comandos.frames(1)
		if Game.sala.room == room_name and not Game.estado.transitioning:
			return
	_verifica.check(false, "tempo esgotado: a sala %s nao abriu (sala atual %s)" % [room_name, Game.sala.room])


## Passa uma cutscene fala a fala com ESPACO (a unica tecla que avanca) ate a sala mudar.
func pular_cutscene() -> void:
	var sala_da_cena := Game.sala.room
	for i in 30:
		if Game.sala.room != sala_da_cena or Game.estado.transitioning:
			return
		await _comandos.press_key(KEY_SPACE)
	_verifica.check(false, "tempo esgotado: ESPACO nao terminou a cutscene %s" % sala_da_cena)


## Solta a caixa que o pato estiver carregando (para um trecho nao herdar a do anterior).
func larga_caixa() -> void:
	var p := player()
	if p.corpo.carrying != null:
		p.corpo.carrying.drop()
		p.corpo.carrying = null


## Para os inimigos comuns da fase (os chefes ficam).
func parar_inimigos() -> void:
	for e in _arvore.get_nodes_in_group("enemy"):
		if e.is_in_group("chefe"):
			continue
		e.set_physics_process(false)
		e.position = Vector2(-500, -500)


## Flores coletaveis com o pe dentro de algum lago (grupo "agua") da fase atual (pedido
## 2026-12-13: nenhuma no fundo d'agua).
func flores_debaixo_dagua() -> int:
	var n := 0
	for f: Node2D in _arvore.get_nodes_in_group("flor"):
		var pe := f.global_position + Vector2(0, -1)
		if _arvore.get_nodes_in_group("agua").any(func(a): return a.get_rect().has_point(pe)):
			n += 1
	return n


func park_birds() -> void:
	for b in _arvore.get_nodes_in_group("ave"):
		b.set_physics_process(false)
		b.position = Vector2(-500, -500)


## Coloca uma rajada no comeco da calmaria (ou da rajada, com blowing).
func set_gust(path: String, blowing: bool) -> void:
	var v: Node2D = node(path)
	v._t = 0 if blowing else v.tempo_ligado
	if not blowing:
		v._empurra = 0.0  # (a rampa do vento suave: nao herda o empurrao de antes)
