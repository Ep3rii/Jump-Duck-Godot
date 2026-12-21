class_name BarrilRolando
extends Node2D
## Barril que rola pela adega da Sala do Trono (fase 6, proposta aprovada em 2026-12-21). Nasce do
## LancadorBarris, desce escadas e degraus caindo, vira de lado nas primeiras 'viradas' paredes (os
## andares em ziguezague da adega) e se despedaca na seguinte. A parede fragil quebra junto com ele. Decisao do dono: encostar no pato tira 1 coracao,
## empurrando e derrubando (o dano de sempre, com o empurrao para longe do barril). Pular por cima
## ou esperar no vao certo sao as saidas. Nao e inimigo: nao leva pisao.
## Origem = meio da base (como o pato); arte barril_rolando.png (tools/arte/revisao_50_trono.py).

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Solids := preload("res://scripts/nucleo/solids.gd")
const Particulas := preload("res://scripts/cenario/particulas.gd")

const VELOCIDADE := 1.6  # px por quadro
const GRAVIDADE := 0.25
const QUEDA_MAX := 4.0
const LADO := 14.0  # caixa solida e de dano
const QUADROS := 16
const PX_POR_QUADRO_DA_ARTE := 2.5  # a tampa da uma volta a cada ~40 px rolados
const ABAIXO_DA_SALA := 64.0

var sentido := 1
var viradas := 0  # paredes em que ainda vira em vez de quebrar
var _queda := 0.0
var _rolado := 0.0


## Corpo ocupado (pe na origem).
func get_rect() -> Rect2:
	return _rect_em(position)


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	var solidos := Solids.snapshot(get_tree())
	var adiante := position + Vector2(VELOCIDADE * sentido, 0.0)
	if Solids.hits(solidos, _rect_em(adiante)):
		_bate_na_parede(_rect_em(adiante))
		return
	position = adiante
	_rolado += VELOCIDADE
	_cai(solidos)
	if position.y > Game.sala.room_height + ABAIXO_DA_SALA:
		queue_free()
		return
	_confere_pato()
	queue_redraw()


func _cai(solidos: Array) -> void:
	_queda = minf(_queda + GRAVIDADE, QUEDA_MAX)
	var passos := int(ceilf(_queda))
	for i in passos:
		if Solids.hits(solidos, _rect_em(position + Vector2(0.0, 1.0))):
			_queda = 0.0
			return
		position.y += 1.0


func _bate_na_parede(adiante: Rect2) -> void:
	var fragil := _parede_fragil_em(adiante)
	if fragil == null and viradas > 0:
		viradas -= 1
		sentido = -sentido
		return
	if fragil != null:
		fragil.quebrar()
	Game.audio.play_sfx("barril_quebra")
	Particulas.emit(get_tree(), "pedrinha", get_rect().get_center(), 8)
	queue_free()


func _parede_fragil_em(area: Rect2) -> ParedeFragil:
	for parede: ParedeFragil in get_tree().get_nodes_in_group("parede_fragil"):
		if not parede.quebrada and parede.get_rect().intersects(area):
			return parede
	return null


func _confere_pato() -> void:
	var pato := get_tree().get_first_node_in_group("player") as Player
	if pato == null or pato.corpo.player_state != "alive":
		return
	if pato.get_mask().intersects(get_rect()):
		pato.dano.tomar_dano(position.x)


func _rect_em(pe: Vector2) -> Rect2:
	return Rect2(pe.x - LADO * 0.5, pe.y - LADO, LADO, LADO)


func _draw() -> void:
	var quadro := posmod(int(_rolado / PX_POR_QUADRO_DA_ARTE) * sentido, QUADROS)
	Sprites.draw_art(self, "barril_rolando", -8.0, -15.0, quadro, QUADROS)
