extends Enemy
## Corvo da torre (pedido 2026-12-13, ideias extras): ave cacadora a servico do Rei Gaviao.
## Patrulha voando de um lado para o outro (alcance px da origem), balancando de leve. Com o
## pato logo abaixo e a frente, da um RASANTE: desce em curva ate a altura do pato, passa por
## ele e sobe de volta do outro lado (um arco em U, sem ficar preso como a aguia). Um golpe
## (pisao ou caixa) derrota.
## Arte: assets/sprites/arte/corvo.png (quadros de 26x27, olhando para a DIREITA: voo 0-15,
## mergulho 16-31, derrota 32-47; tools/arte/revisao_40_ideias.py). Origem = meio do corpo.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "corvo"
const QUADRO_W := 26.0
const Q_MERGULHO := 16
const DERROTA := 32
const PIVO := Vector2(13, 13)
const VEL_VOO := 0.6
const RASANTE_QUADROS := 70  # duracao do arco do rasante
const RASANTE_LARGURA := 96.0  # quanto ele anda para o lado durante o rasante
const ESPERA := 120  # quadros entre um rasante e outro
const AVISTA_X := 56.0
const AVISTA_Y := 120.0

@export var alcance := 64.0

var estado := "voo"  # voo | rasante
var dir := -1
var _home := Vector2.ZERO
var _t := 0.0
var _timer := 0
var _espera := 60
var _inicio := Vector2.ZERO  # onde o rasante comecou
var _fundo := 0.0  # quanto o rasante desce (ate a altura do pato)


func _enemy_ready() -> void:
	add_to_group("corvo")
	add_to_group("ave")  # (os testes estacionam as aves pelo grupo)
	effect_offset = Vector2(0, -4)
	particula_derrota = "pena"
	_home = position


func get_mask() -> Rect2:
	return Rect2(roundf(position.x) - 9.0, roundf(position.y) - 7.0, 18.0, 14.0)


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing" or derrotado:
		return
	_t += 1.0
	_espera = maxi(0, _espera - 1)
	if estado == "rasante":
		_passo_rasante()
	elif not _avistou(get_tree().get_first_node_in_group("player") as Node2D):
		_passo_voo()
	queue_redraw()


func _passo_voo() -> void:
	position.x += dir * VEL_VOO
	if absf(position.x - _home.x) >= alcance:
		dir = 1 if position.x < _home.x else -1
	position.y = move_toward(position.y, _home.y + sin(_t * 0.05) * 3.0, 1.0)


## Arco em U: x anda reto para o lado, y desce e volta (meia senoide).
func _passo_rasante() -> void:
	_timer += 1
	var k := float(_timer) / RASANTE_QUADROS
	position = _inicio + Vector2(dir * RASANTE_LARGURA * k, _fundo * sin(k * PI))
	if _timer < RASANTE_QUADROS:
		return
	estado = "voo"
	_espera = ESPERA
	_home.x = clampf(position.x, _home.x - alcance, _home.x + alcance)


func _avistou(p: Node2D) -> bool:
	if p == null or _espera > 0:
		return false
	var dx := (p.position.x - position.x) * dir
	var dy := p.position.y - position.y
	if dx <= 0.0 or dx > AVISTA_X or dy <= 8.0 or dy > AVISTA_Y:
		return false
	estado = "rasante"
	_timer = 0
	_inicio = position
	_fundo = dy - 6.0
	Game.audio.play_sfx("swoop")
	return true


func derrota_inicio() -> int:
	return DERROTA if Sprites.has_art(ARTE) else -1


func _draw() -> void:
	var q := int(_t * 16.0 / 30.0) % 16
	if estado == "rasante":
		q = Q_MERGULHO + clampi(int(float(_timer) * 16.0 / RASANTE_QUADROS), 0, 15)
	if derrotado:
		q = DERROTA + derrota_quadro
	var n := maxi(1, int(round(Sprites.art(ARTE).get_width() / QUADRO_W)))
	Sprites.draw_bicho(self, ARTE, q, n, PIVO, dir < 0)
