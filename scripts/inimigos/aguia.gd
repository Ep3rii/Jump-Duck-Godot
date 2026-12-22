extends Enemy
## Aguia (fora de todas as fases desde 2026-12-22): ave de rapina grande. Circula no alto em volta da posicao inicial.
## Quando o pato chega perto (abaixo dela), grita e treme por meio segundo, mira onde ele esta
## e MERGULHA EM DIAGONAL em linha reta. Se bate no chao ou numa parede, fica com o bico
## preso um tempo (a melhor hora para pisar nela); depois sobe de volta para o alto.
## Precisa de 2 golpes (pisao ou caixa arremessada). Origem = meio do corpo.
## Arte: assets/sprites/arte/aguia.png (quadros de 37x37: voo 0-15, mergulho 16-31, bico preso
## no chao 32-47, grito 48-63, bico preso na parede 64-79, derrota 80-95 rodopiando;
## tools/arte/revisao_02_inimigos.py) e tontura.png (estrelinhas do bico preso).

const Solids := preload("res://scripts/nucleo/solids.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")
const QUADROS := 96  # ver acima; o numero real sai da largura da tira (arte antiga: 48)
## Quadro da arte nova (37x37: cabe o rodopio, as asas no alto e o bico preso sem cortar nada).
const QUADRO_W := 37.0
const QUADRO_H := 37
const QUADRO_W_ANTIGO := 31.0  # arte antiga de 48 quadros de 31x26
const MERGULHO := 16
const PRESA := 32
const GRITO := 48
const PAREDE := 64
const DERROTA := 80
const PIVO := Vector2(18, 18)  # meio do corpo, no quadro (px do jogo)
const PIVO_ANTIGO := Vector2(14, 13)
## Bico preso no chao (quadros 32..47): a ponta do bico e o pixel mais baixo do desenho e fica
## fixa em (27, 28) em todos os quadros; ela vai no ponto em que o bico encosta no piso.
const PIVO_PRESA := Vector2(27, 28)
const PIVO_PRESA_ANTIGO := Vector2(19, 18)  # arte antiga de 48 quadros
## Bico preso na parede (quadros 64..79): a ponta do bico (o pixel mais a direita) fica fixa
## em (33, 18) e encosta na parede.
const PIVO_PAREDE := Vector2(33, 18)

const WARN_TIME := 32
const DIVE_SPEED := 3.4
const STUCK_TIME := 50
const RISE_SPEED := 1.2
const COOLDOWN := 110
const SEE_RANGE := 150.0
const CIRCLE := Vector2(28, 8)  # raio do voo em circulo (x, y)

const COL_STAR := Color("#fee761")  # amarelo da Endesga 32 (reserva sem tontura.png)
const TONTURA_FPS := 16.0

var state := "circulo"  # circulo | aviso | mergulho | presa | subindo
var home := Vector2.ZERO
var dir := -1
var _a := 0.0
var _timer := 0
var _cooldown := 40
var _anim := 0.0
var _vel := Vector2.ZERO
var _target := Vector2.ZERO
var _travel := 0.0
var _max_travel := 0.0
## Bico preso: true = bateu no chao (pose de bico para baixo); false = bateu numa parede.
var _presa_chao := true
## Onde a ponta do bico encosta no piso, relativo a position (so com _presa_chao).
var _bico := Vector2.ZERO


func _enemy_ready() -> void:
	add_to_group("ave")
	max_hp = 2
	hp = max_hp
	hurt_frames = 40
	home = position
	effect_offset = Vector2.ZERO
	particula_derrota = "pena"
	particulas_qtd = 14
	derrota_gravidade = 420.0  # cai rodopiando (e para no piso)
	derrota_fundo = 7.0  # o rodopio desce ate ~11 px abaixo da origem


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 8.0, roundf(position.y) - 6.0, 16.0, 10.0)


func stomp_line_y() -> float:
	return position.y - 3.0


func _circle_point() -> Vector2:
	return home + Vector2(cos(_a) * CIRCLE.x, sin(_a * 2.0) * CIRCLE.y)


func hit(damage: int = 1) -> void:
	var before := hp
	super(damage)
	if hp > 0 and hp < before:
		state = "subindo"  # levou o golpe: volta para o alto


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing":
		return
	_anim += 1.0
	_cooldown -= 1
	var p := get_tree().get_first_node_in_group("player") as Player
	match state:
		"circulo":
			_passo_circulo(p)
		"aviso":
			_passo_aviso(p)
		"mergulho":
			_dive_step()
		"presa":
			_passo_presa()
		"subindo":
			_passo_subindo()
	queue_redraw()


## Circula no alto; vendo o pato (e sem cooldown), grita e treme antes de mergulhar.
func _passo_circulo(p: Player) -> void:
	_a += 0.025
	var c := _circle_point()
	dir = 1 if c.x > position.x else -1
	position = position.move_toward(c, 1.5)
	if _cooldown <= 0 and _sees(p):
		state = "aviso"
		_timer = WARN_TIME
		Game.audio.play_sfx("screech")


func _passo_aviso(p: Player) -> void:
	_timer -= 1
	if p != null:
		dir = 1 if p.position.x >= position.x else -1
	if _timer <= 0:
		_start_dive(p)


func _passo_presa() -> void:
	_timer -= 1
	if _timer <= 0:
		state = "subindo"


## Volta para o circulo no alto; chegando, o cooldown segura o proximo mergulho.
func _passo_subindo() -> void:
	var c := _circle_point()
	dir = 1 if c.x > position.x else -1
	position = position.move_toward(c, RISE_SPEED)
	if position.distance_to(c) < 1.0:
		state = "circulo"
		_cooldown = COOLDOWN


func _sees(p: Player) -> bool:
	if p == null or p.corpo.player_state != "alive":
		return false
	var d: Vector2 = p.position + Vector2(0, -8) - position
	return d.y > 16.0 and d.length() < SEE_RANGE \
		and Solids.line_clear(Solids.snapshot(get_tree()), position, p.position + Vector2(0, -8), 5.0)


## Mira o meio do pato e segue reto ate passar 40 px do alvo ou bater em algo.
func _start_dive(p: Player) -> void:
	if p == null:
		state = "subindo"
		return
	_target = p.position + Vector2(0, -8)
	var d := _target - position
	if d.length() < 1.0:
		state = "subindo"
		return
	_vel = d.normalized() * DIVE_SPEED
	_travel = 0.0
	_max_travel = d.length() + 40.0
	state = "mergulho"
	Game.audio.play_sfx("swoop")


func _dive_step() -> void:
	var snap := Solids.snapshot(get_tree())
	var next := position + _vel
	var r := Rect2(roundf(next.x) - 6.0, roundf(next.y) - 4.0, 12.0, 8.0)
	if Solids.hits(snap, r):
		_prende(snap)
		return
	position = next
	_travel += DIVE_SPEED
	if _travel >= _max_travel or position.y > Game.sala.room_height:
		state = "subindo"


## Caixa de colisao do mergulho com o centro em p.
func _caixa(p: Vector2) -> Rect2:
	return Rect2(roundf(p.x) - 6.0, roundf(p.y) - 4.0, 12.0, 8.0)


## Bateu em algo no mergulho: fica de bico preso. Se o choque foi embaixo (o passo so em y ja
## colide), encosta a ave no topo do solido, com a ponta do bico no piso; se foi de lado
## (parede), encosta na parede e nao usa a pose de bico para baixo.
func _prende(snap: Array) -> void:
	state = "presa"
	_timer = STUCK_TIME
	Game.audio.play_sfx("thud")
	var so_y := Solids.hits(snap, _caixa(position + Vector2(0.0, _vel.y)))
	var so_x := Solids.hits(snap, _caixa(position + Vector2(_vel.x, 0.0)))
	_presa_chao = _vel.y > 0.0 and (so_y or not so_x)
	position = Vector2(roundf(position.x), roundf(position.y))
	if _presa_chao:
		_encosta_no_chao(snap)
	else:
		_encosta_na_parede(snap)


## Desce de 1 em 1 px ate a caixa encostar no topo do solido (sem entrar nele).
func _encosta_no_chao(snap: Array) -> void:
	for i in 8:
		if Solids.hits(snap, _caixa(position + Vector2(0, 1))):
			break
		position.y += 1.0
	# a base da caixa (position.y + 4) e o topo do piso: o pixel do bico fica logo acima
	_bico = Vector2(0.0, 3.0)


## Anda de 1 em 1 px no sentido do mergulho ate encostar na parede, e fica virada para ela.
func _encosta_na_parede(snap: Array) -> void:
	var sx := signf(_vel.x)
	if sx == 0.0:
		return
	for i in 8:
		if Solids.hits(snap, _caixa(position + Vector2(sx, 0))):
			break
		position.x += sx
	dir = 1 if sx > 0.0 else -1


# ---------------------------------------------------------------- desenho
func _quadros_tira() -> int:
	var t := Sprites.art("aguia")
	var w := QUADRO_W if t.get_height() >= QUADRO_H else QUADRO_W_ANTIGO
	return maxi(1, int(round(t.get_width() / w)))


func derrota_inicio() -> int:
	return DERROTA if _quadros_tira() >= DERROTA + 16 else -1


func _draw() -> void:
	# circulando/subindo: voo 0..15; aviso: grito 48..63 (parada no ar, bico abrindo); mergulho:
	# 16..31; bico preso no chao: 32..47 (tentando se soltar); preso numa parede: 64..79 (bico
	# enfiado de lado, asas batendo); derrota: 80..95. Estrelinhas (tontura.png) no bico preso.
	var n := _quadros_tira()
	var s := -1.0 if dir < 0 else 1.0
	var pose := _pose(n >= DERROTA + 16, s)
	Sprites.draw_bicho(self, "aguia", pose[0], n, pose[1], dir < 0, Color.WHITE, pose[2])
	if state == "presa" and not derrotado:
		_draw_tontura(s)


## [quadro, pivo, deslocamento] do desenho no estado atual ('nova' = arte de 96 quadros).
func _pose(nova: bool, s: float) -> Array:
	var pivo := PIVO if nova else PIVO_ANTIGO
	if derrotado:
		return [DERROTA + derrota_quadro, pivo, Vector2.ZERO]
	match state:
		"aviso":
			return [int(_anim * 16.0 / 18.0) % 16 + (GRITO if nova else 0), pivo, Vector2.ZERO]
		"mergulho":
			return [MERGULHO + int(_anim / 2.0) % 16, pivo, Vector2.ZERO]
		"presa":
			return _pose_presa(nova, s)
	return [int(_anim * 16.0 / 36.0) % 16, pivo, Vector2.ZERO]


## Bico preso: a ponta do bico vai no ponto de contato. Na parede, a caixa do mergulho encosta
## nela a 6 px da origem: a ponta do bico fica no ultimo px antes dela e o contorno entra 1 px.
func _pose_presa(nova: bool, s: float) -> Array:
	if _presa_chao:
		return [PRESA + int(_anim / 2.0) % 16, PIVO_PRESA if nova else PIVO_PRESA_ANTIGO, _bico]
	if nova:
		return [PAREDE + int(_anim / 2.0) % 16, PIVO_PAREDE, Vector2(5.0 * s, 0.0)]
	return [int(_anim * 16.0 / 12.0) % 16, PIVO_ANTIGO, Vector2.ZERO]


## Estrelinhas acima da cabeca: atras e acima do bico (chao) ou acima do corpo (parede).
func _draw_tontura(s: float) -> void:
	var meio := Vector2(-4.0 * s, -15.0) + _bico if _presa_chao else Vector2(-2.0 * s, -10.0)
	if Sprites.has_art("tontura"):
		var fq := int(_anim * TONTURA_FPS / 60.0) % 16
		Sprites.draw_art(self, "tontura", meio.x - 6.0, meio.y - 6.0, fq, 16)
		return
	for i in 3:
		var ang := _anim * 0.15 + i * TAU / 3.0
		var c := (meio + Vector2(cos(ang) * 9.0, sin(ang) * 2.0)).floor()
		draw_rect(Rect2(c.x, c.y - 1, 1, 3), COL_STAR)
		draw_rect(Rect2(c.x - 1, c.y, 3, 1), COL_STAR)
