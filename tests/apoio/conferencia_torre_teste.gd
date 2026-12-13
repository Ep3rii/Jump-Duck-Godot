class_name ConferenciaTorreTeste
extends RefCounted
## Conferencias comuns das fases da torre geradas: a entrada andando pela borda, as tochas de
## parede, o piso com tapete e a decoracao nova da torre.

var _arvore: SceneTree
var _verifica: VerificacaoTeste
var _comandos: ComandosTeste
var _mundo: MundoTeste


func _init(arvore: SceneTree, verifica: VerificacaoTeste, comandos: ComandosTeste, mundo: MundoTeste) -> void:
	_arvore = arvore
	_verifica = verifica
	_comandos = comandos
	_mundo = mundo


## Comeco de uma fase com entrada andando: o pato vem da borda (estado "chegando", sem obedecer
## e com o relogio parado) ate o ponto inicial, e ai volta a obedecer.
func confere_chegada(alvo: Vector2) -> void:
	var p := _mundo.player()
	var t0 := Game.partida.level_elapsed_seconds
	_verifica.check(p.corpo.player_state == "chegando" and p.position.x < alvo.x and p.caminhada.ponto_inicial() == alvo,
		"%s: o pato entra andando pela borda ate %s (%s, x=%.0f)" % [Game.estado.current_level_name, alvo, p.corpo.player_state, p.position.x])
	for i in 300:
		await _comandos.frames(1)
		if p.corpo.player_state != "chegando":
			break
	_verifica.check(p.corpo.player_state == "alive" and p.position == alvo and Game.partida.level_elapsed_seconds - t0 < 0.1,
		"chega ao ponto inicial e volta a obedecer, sem contar tempo (%s)" % [p.position])


## Tochas de parede (decoracao tipo Tocha, que da luz) e o piso com tapete (linha 11 do
## tileset de pedra).
func confere_torre() -> void:
	var tochas := _arvore.get_nodes_in_group("luz").filter(
		func(n: Node) -> bool: return n is Decoracao and (n as Decoracao).tipo == TipoDecoracao.TOCHA)
	_verifica.check(tochas.size() >= 1 and (tochas[0].luzes() as Array).size() == 1,
		"%s: tochas de parede acesas (%d)" % [Game.estado.current_level_name, tochas.size()])
	var terreno: TileMapLayer = _mundo.node("Terreno")
	var tapete := terreno.get_used_cells().filter(func(c): return terreno.get_cell_atlas_coords(c).y == 11)
	_verifica.check(tapete.size() >= 4, "%s: piso com tapete no fim (%d blocos)" % [Game.estado.current_level_name, tapete.size()])


## Decoracao nova da torre (tipos 24..36 de decoracao.gd, revisao_34): cenario cheio, nada
## colide, as velas/candelabros/janelas acendem e toda peca tem a arte.
func confere_decor_torre(minimo: int) -> void:
	var Spr = load("res://scripts/nucleo/sprites.gd")
	var decor := _arvore.current_scene.get_node("Decoracao").find_children("*", "Node2D", true, false).filter(
		func(n: Node) -> bool: return n is Decoracao and (n as Decoracao).tipo >= TipoDecoracao.ESTANTE)
	var tipos := {}
	var acesas := 0
	var com_arte := true
	var solidas := 0
	for d in decor:
		tipos[d.tipo] = true
		if d.is_in_group("luz") and not (d.luzes() as Array).is_empty():
			acesas += 1
		if d.tipo in TorreDecoracao.TORRE_CHAO:
			com_arte = com_arte and Spr.has_art(TorreDecoracao.TORRE_CHAO[d.tipo][0])
		elif d.tipo in TorreDecoracao.TORRE_PAREDE:
			com_arte = com_arte and Spr.has_art(TorreDecoracao.TORRE_PAREDE[d.tipo][0])
		if d.is_in_group("solid"):
			solidas += 1
	_verifica.check(decor.size() >= minimo and tipos.size() >= 6,
		"%s: cenario cheio com a decoracao da torre (%d pecas, %d tipos)" % [Game.estado.current_level_name, decor.size(), tipos.size()])
	_verifica.check(acesas >= 1 and com_arte and solidas == 0,
		"%s: velas/candelabros/janelas acendem (%d), toda peca tem arte e nada colide" % [Game.estado.current_level_name, acesas])
