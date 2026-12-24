@tool
class_name TroncoBoiando
extends Node2D
## Tronco boiando no brejo (arena do jacare e fases do brejo): plataforma solida que fica na
## superficie da agua, balanca 1 px devagar e afunda 1-2 px quando o pato (ou uma caixa) para em
## cima, levando junto quem esta em cima (como plataforma.gd). Nao vai e volta.
## Arte: assets/sprites/arte/tronco_boiando.png (tools/arte/revisao_21_brejo_tronco.py), pedacos
## de 16x16 com 16 quadros: linha 0 ponta esquerda, 1 meio, 2 ponta direita, 3 meio com musgo.
## A linha 10 do quadro e a linha d'agua.
##
## ORIGEM: canto esquerdo do tronco NA SUPERFICIE da agua (o y da superficie do no Agua =
## posicao dele - 16 * tiles_h). Largura em blocos de 16 px (2 a 4). A parte solida vai de 6 px
## acima da superficie ate 3 px abaixo (o topo do tronco, onde o pato pisa, fica em y - 6).
## Nadando na superficie o pato bate de lado no tronco: sobe pulando ou passa mergulhando.
##
## MORDIDO (jacare_chefe.gd, mordida presa no tronco): mordido(true) quando a bocarra do chefe
## crava na ponta do tronco. Enquanto isso ele afunda mais (afunda_mordido), mais depressa, e
## treme 1 px (o jacare se debatendo e puxando), levando junto quem esta em cima; mordido(false)
## solta e ele volta a boiar como antes. pato_em_cima() diz se o pato esta parado nele (o bote do
## chefe acerta quem ficou no tronco).
##
## PARTIDO (emboscada_jacare.gd): partir() racha o tronco em dois; ele deixa de ser solido, afunda e
## volta a boiar depois de VOLTA_QUADROS, quando nada estiver no lugar.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const Solids := preload("res://scripts/nucleo/solids.gd")

const ARTE := "tronco_boiando"
## 16 quadros por metade: linha 0 a esquerda, 1 a direita (tools/arte/revisao_48_territorio.py).
const ARTE_PARTIDO := "tronco_partido"
const PARTIR_QUADROS := 32
const VOLTA_QUADROS := 300
const QUADROS := 16
const FPS := 8.0
const LINHA_AGUA := 10.0  # linha do quadro na superficie
## Retangulo solido em relacao a origem: topo 6 px acima da superficie, 9 px de altura.
const TOPO := -6.0
const ALTURA := 9.0
## Quadros de fisica por pixel ao afundar/voltar (afunda devagar, como madeira de verdade).
const PASSO_AFUNDA := 5
## Mordido: quadros de fisica por pixel (afunda depressa) e periodo do tremor (quadros).
const PASSO_MORDIDO := 2
const TREMOR_QUADROS := 5
## Fracao por quadro com que o desenho alcanca a colisao, que anda de 1 em 1 px. Mordido, quase de uma vez:
## o tranco do jacare e de proposito.
const ALCANCE_DO_DESENHO := 0.12
const ALCANCE_MORDIDO := 0.6
## O tronco fica na frente da agua (o no Agua das fases usa z_index -480) e atras do pato.
const Z := -475

@export_range(2, 4) var tiles_w: int = 3:
	set(v):
		tiles_w = clampi(v, 2, 4)
		queue_redraw()
## Quantos px ele afunda com alguem em cima.
@export_range(0, 3) var afunda_px := 2
## Quantos px ele sobe e desce sozinho (balanco na agua parada).
@export_range(0, 2) var balanco_px := 1
## Quantos px ele afunda com a boca do jacare cravada nele.
@export_range(0, 4) var afunda_mordido := 3
## Defasagem do balanco (s): troncos vizinhos nao balancam juntos.
@export var fase := 0.0
## Usa o pedaco com musgo e cogumelo no meio (troncos de 3 ou 4 blocos).
@export var musgo := true:
	set(v):
		musgo = v
		queue_redraw()

var last_delta := Vector2.ZERO
var _y_desenhado := 0.0
## Px afundados agora (0..afunda_px) pelo peso de quem esta em cima (so leitura).
var afundado_px: int:
	get:
		return _afundado
var _origin := Vector2.ZERO
var _afundado := 0
var _passo := 0
var _time := 0.0
var _q := -1
var _mordido := false
var _partido := 0  # quadros ate voltar (0 = inteiro)
var _tremor := 0  # quadros de fisica desde que foi mordido (ritmo do tremor)


func _ready() -> void:
	add_to_group("solid")
	add_to_group("plataforma")
	add_to_group("tronco_boiando")
	z_as_relative = false
	z_index = Z
	texture_filter = Sprites.ART_FILTER
	_origin = position
	_y_desenhado = position.y


## Som do passo do pato em cima (contrato de PassosPato).
func som_do_chao() -> String:
	return "madeira"


func get_rect() -> Rect2:
	return Rect2(position.x, position.y + TOPO, 16.0 * tiles_w, ALTURA)


## Plataformas aceitam set_active (placas de pressao); o tronco nao liga nem desliga.
func set_active(_on: bool) -> void:
	pass


## A boca do jacare chefe cravou (true) ou soltou (false) o tronco.
func mordido(on: bool) -> void:
	if on == _mordido:
		return
	_mordido = on
	_tremor = 0
	_passo = 0


func esta_mordido() -> bool:
	return _mordido


## A boca se fechou nele: racha, larga quem estava em cima e some por uns segundos.
func partir() -> void:
	mordido(false)
	_partido = VOLTA_QUADROS
	remove_from_group("solid")
	queue_redraw()


func esta_partido() -> bool:
	return _partido > 0


func _passo_partido() -> void:
	_partido = maxi(1, _partido - 1)
	queue_redraw()
	if _partido > 1 or Solids.corpo_em(get_tree(), get_rect()):
		return
	_partido = 0
	_afundado = 0
	position.y = _origin.y
	add_to_group("solid")


## O pato (vivo) esta parado em cima do tronco?
func pato_em_cima() -> bool:
	for r in _riders():
		if r.is_in_group("player"):
			return true
	return false


## Quem esta em cima (pato vivo e caixas paradas), como em plataforma.gd.
func _riders() -> Array:
	return PassageirosPlataforma.em_cima(get_tree(), get_rect())


func _process(delta: float) -> void:
	_time += delta
	var q := int(_time * FPS)
	if q != _q:
		_q = q
		queue_redraw()


## Balanco sozinho: 0 ou balanco_px, trocando a cada ~0,7 s (pixel inteiro, nada de meio pixel).
func _balanco() -> int:
	if balanco_px <= 0:
		return 0
	return balanco_px if fposmod(_time * 0.7 + fase, 1.0) < 0.5 else 0


func _physics_process(_delta: float) -> void:
	last_delta = Vector2.ZERO
	if Engine.is_editor_hint() or Game.estado.game_state != "playing":
		return
	if esta_partido():
		_passo_partido()
		return
	var riders := _riders()
	var alvo := afunda_px if not riders.is_empty() else 0
	if _mordido:
		alvo = maxi(alvo, afunda_mordido)
		_tremor += 1
	_passo += 1
	if _passo >= (PASSO_MORDIDO if _mordido else PASSO_AFUNDA):
		_passo = 0
		if _afundado < alvo:
			_afundado += 1
		elif _afundado > alvo:
			_afundado -= 1
	var mexe := 0
	if _mordido:
		# o jacare se debate: o tronco sobe 1 px e volta, num ritmo quebrado (nao e balanco)
		mexe = -1 if int(_tremor / float(TREMOR_QUADROS)) % 3 == 1 else 0
	elif riders.is_empty():
		mexe = _balanco()
	var y := _origin.y + _afundado + mexe
	_alcancar_no_desenho(y)
	if y == position.y:
		return
	var old := position
	position.y = y
	last_delta = position - old
	for rider in riders:
		rider.carry_by(last_delta, self)


func _alcancar_no_desenho(y: float) -> void:
	if _y_desenhado == y:
		return
	_y_desenhado = lerpf(_y_desenhado, y, ALCANCE_MORDIDO if _mordido else ALCANCE_DO_DESENHO)
	if absf(_y_desenhado - y) < 0.05:
		_y_desenhado = y
	queue_redraw()


## Contrato de PassageirosPlataforma: a fracao que a colisao em pixel inteiro nao mostra.
func desvio_do_desenho() -> Vector2:
	return Vector2(0.0, _y_desenhado - position.y)


func _draw() -> void:
	if not Engine.is_editor_hint():
		draw_set_transform(desvio_do_desenho())
	if esta_partido():
		_desenhar_partido()
		return
	if not Sprites.has_art(ARTE):
		draw_rect(Rect2(0, TOPO, 16.0 * tiles_w, ALTURA), Color("733e39"))
		return
	var q0 := int(_time * FPS) + int(fase * 16.0)
	for i in tiles_w:
		var linha := 1
		if i == 0:
			linha = 0
		elif i == tiles_w - 1:
			linha = 2
		elif musgo and i == 1:
			linha = 3
		var q := posmod(q0 + i * 5, QUADROS)
		draw_texture_rect_region(Sprites.art(ARTE), Rect2(i * 16.0, -LINHA_AGUA, 16.0, 16.0),
			Rect2(q * 16.0, linha * 16.0, 16.0, 16.0))


func _desenhar_partido() -> void:
	var quadro := (VOLTA_QUADROS - _partido) * QUADROS / PARTIR_QUADROS
	if quadro >= QUADROS:
		return
	for metade in 2:
		draw_texture_rect_region(Sprites.art(ARTE_PARTIDO), Rect2(metade * 16.0 * (tiles_w - 1), -LINHA_AGUA, 16.0, 16.0),
			Rect2(quadro * 16.0, metade * 16.0, 16.0, 16.0))
