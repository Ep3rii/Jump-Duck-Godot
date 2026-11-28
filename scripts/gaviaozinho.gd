extends Enemy
## Gaviaozinho (fase4 a fase8 e fase_final.tscn): ave de rapina pequena. Voa de um lado para o outro num trajeto
## fixo (alcance para cada lado da posicao inicial). Quando ve o pato mais abaixo e um pouco
## a frente, grita, para no ar um instante e da um RASANTE: desce em arco, com o ponto mais
## baixo onde o pato estava, e sobe do outro lado (da para fugir correndo durante o grito).
## Pisao ou caixa arremessada derrota (1 golpe). Nao atravessa paredes no rasante (so
## mergulha com o caminho livre). Origem = meio do corpo. Arte: assets/sprites/arte/
## gaviaozinho.png (quadros de 27x29: voo 0-15, rasante 16-31 pela fase do arco, grito 32-47,
## derrota 48-63 rodopiando; tools/arte/revisao_02_inimigos.py).

const Solids := preload("res://scripts/solids.gd")
const Sprites := preload("res://scripts/sprites.gd")
const QUADROS := 64  # voo 0..15, rasante 16..31, grito 32..47, derrota 48..63
## Quadro da arte nova (27x29: cabe a asa no alto, as garras do rasante e o rodopio sem cortar);
## o numero de quadros sai da largura da tira. A arte antiga tinha 32 quadros de 23x19.
const QUADRO_W := 27.0
const QUADRO_H := 29
const QUADRO_W_ANTIGO := 23.0
const RASANTE := 16
const GRITO := 32
const DERROTA := 48
const PIVO := Vector2(13, 14)  # meio do corpo, no quadro (px do jogo)
const PIVO_ANTIGO := Vector2(10, 10)

const WARN_TIME := 22
const COOLDOWN := 90
const SWOOP_SPEED := 2.4  # px por frame na horizontal durante o rasante
const SEE_DX_MIN := 32.0  # o pato precisa estar entre 32 e 112 px para o lado
const SEE_DX := 112.0
const SEE_DY := 150.0  # ... e ate esta distancia para baixo


## Quanto voa para cada lado da posicao inicial (px).
@export var alcance := 64.0:
	set(v):
		alcance = v
		queue_redraw()
@export var velocidade := 0.8

var state := "voo"  # voo | aviso | rasante
var dir := -1
var start_x := 0.0
var cruise_y := 0.0
var _timer := 0
var _cooldown := 30
var _anim := 0.0
var _sx := 0.0
var _span := 0.0
var _depth := 0.0
var _t := 0.0
var _dt := 0.0
var _aim := Vector2.ZERO  # onde o pato estava quando o gaviao gritou


func _enemy_ready() -> void:
	add_to_group("ave")
	start_x = position.x
	cruise_y = position.y
	effect_offset = Vector2.ZERO
	particula_derrota = "pena"
	derrota_gravidade = 420.0  # cai rodopiando (e para no piso)
	derrota_fundo = 4.0  # o rodopio desce ate ~8 px abaixo da origem


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 8.0, roundf(position.y) - 6.0, 16.0, 10.0)


func stomp_line_y() -> float:
	return position.y - 2.0


func _physics_process(_delta: float) -> void:
	if Game.game_state != "playing":
		return
	_anim += 1.0
	_cooldown -= 1
	var p := get_tree().get_first_node_in_group("player")
	match state:
		"voo":
			position.x += dir * velocidade
			if position.x <= start_x - alcance:
				dir = 1
			elif position.x >= start_x + alcance:
				dir = -1
			position.y = move_toward(position.y, cruise_y + sin(_anim * 0.08) * 2.0, 1.0)
			if _cooldown <= 0 and _sees(p):
				state = "aviso"
				_timer = WARN_TIME
				dir = 1 if p.position.x >= position.x else -1
				_aim = p.position
				Game.play_sfx("screech")
		"aviso":
			_timer -= 1
			if _timer <= 0:
				_start_swoop(p)
		"rasante":
			_t += _dt
			var t := minf(_t, 1.0)
			position.x = _sx + dir * _span * t
			position.y = cruise_y + _depth * sin(PI * t)
			if _t >= 1.0:
				state = "voo"
				_cooldown = COOLDOWN
	queue_redraw()


func _sees(p: Node2D) -> bool:
	if p == null or p.player_state != "alive":
		return false
	var dx: float = p.position.x - position.x
	var dy: float = p.position.y - position.y
	return absf(dx) >= SEE_DX_MIN and absf(dx) < SEE_DX and dy > 24.0 and dy < SEE_DY


## Arco cujo ponto mais baixo e onde o pato estava no grito (o pe dele menos 8 px).
func _start_swoop(p: Node2D) -> void:
	state = "voo"
	_cooldown = 30
	if p == null:
		return
	_span = clampf(absf(_aim.x - position.x) * 2.0, 2.0 * SEE_DX_MIN, 2.0 * SEE_DX)
	_depth = maxf(16.0, _aim.y - 8.0 - cruise_y)
	_sx = position.x
	# caminho livre? (amostra o arco)
	var snap := Solids.snapshot(get_tree())
	var prev := position
	for i in range(1, 11):
		var t := i / 10.0
		var q := Vector2(_sx + dir * _span * t, cruise_y + _depth * sin(PI * t))
		if not Solids.line_clear(snap, prev, q, 5.0):
			return
		prev = q
	state = "rasante"
	_t = 0.0
	_dt = SWOOP_SPEED / _span
	Game.play_sfx("swoop")


# ---------------------------------------------------------------- desenho
func _quadros_tira() -> int:
	var t := Sprites.art("gaviaozinho")
	var w := QUADRO_W if t.get_height() >= QUADRO_H else QUADRO_W_ANTIGO
	return maxi(1, int(round(t.get_width() / w)))


func derrota_inicio() -> int:
	return DERROTA if _quadros_tira() >= DERROTA + 16 else -1


func _draw() -> void:
	# voo: 0..15 batendo as asas; rasante: 16..31 escolhido pela fase do arco (_t: desce de bico
	# para baixo, abre as garras no ponto mais baixo, sobe batendo); aviso: grito 32..47 (bico
	# abrindo, crista arrepiada, asas erguendo); derrota: 48..63. Tudo pintado: nada de tingir.
	var n := _quadros_tira()
	var q := int(_anim * 16.0 / 30.0) % 16
	if derrotado:
		q = DERROTA + derrota_quadro
	elif state == "rasante":
		q = RASANTE + clampi(int(_t * 16.0), 0, 15)
	elif state == "aviso":
		q = int(_anim * 16.0 / 18.0) % 16
		if n >= GRITO + 16:
			q += GRITO
	var pivo := PIVO if n >= DERROTA + 16 else PIVO_ANTIGO
	Sprites.draw_bicho(self, "gaviaozinho", q, n, pivo, dir < 0)
