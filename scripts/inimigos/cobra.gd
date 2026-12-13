extends Enemy
## Cobra da fazenda (pedido 2026-12-13, ideias extras): patrulha o chao como a raposa
## (PatrulhaChao) e, com o pato logo a frente na mesma altura, da o BOTE: recua, estica o corpo
## para a frente (a mascara cresce BOTE_ALCANCE px) e volta; depois espera BOTE_ESPERA quadros
## para o proximo. Um pisao derrota (em qualquer momento).
## Arte: assets/sprites/arte/cobra.png (quadros de 23x17, olhando para a DIREITA: rasteja 0-15,
## bote 16-31, derrota 32-47; tools/arte/revisao_40_ideias.py). Origem = pe, no chao.

const Solids := preload("res://scripts/nucleo/solids.gd")
const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "cobra"
const QUADRO_W := 23.0
const Q_BOTE := 16
const DERROTA := 32
const PIVO := Vector2(12, 16)
const BOTE_QUADROS := 32  # duracao do bote (os 16 desenhos a 30 fps)
const BOTE_ALCANCE := 12.0  # quanto a mascara avanca no meio do bote
const BOTE_ESPERA := 90
const AVISTA_X := 40.0  # distancia do pato a frente que dispara o bote
const AVISTA_Y := 12.0

@export var alcance := 48.0
@export var olha_esquerda := true

var estado := "rasteja"  # rasteja | bote
var _patrulha: PatrulhaChao
var _timer := 0
var _espera := 0
var _t := 0.0


func _enemy_ready() -> void:
	add_to_group("cobra")
	effect_offset = Vector2(0, -6)
	particula_derrota = "pelo"
	_patrulha = PatrulhaChao.new(position.x, alcance, 0.35, olha_esquerda)


## Mascara do tamanho da do pato; no bote, a cabeca avanca para a frente.
func get_mask() -> Rect2:
	var r := Rect2(roundf(position.x) - 8.0, roundf(position.y) - 12.0, 16.0, 12.0)
	var frente := avanco_do_bote() * _patrulha.dir
	return r.merge(r.grow_individual(maxf(0.0, -frente), 0.0, maxf(0.0, frente), 0.0))


## Quanto a cabeca esta para a frente agora (0 fora do bote; maximo no meio dele).
func avanco_do_bote() -> float:
	if estado != "bote":
		return 0.0
	var k := float(BOTE_QUADROS - _timer) / BOTE_QUADROS
	return BOTE_ALCANCE * sin(k * PI)


func _physics_process(_delta: float) -> void:
	if Game.estado.game_state != "playing" or derrotado:
		return
	_t += 1.0
	_espera = maxi(0, _espera - 1)
	if estado == "bote":
		_passo_bote()
	elif _avistou(get_tree().get_first_node_in_group("player") as Node2D):
		estado = "bote"
		_timer = BOTE_QUADROS
		Game.audio.play_sfx("bite")
	else:
		position.x = _patrulha.passo(position, Solids.snapshot(get_tree()))
	queue_redraw()


func _passo_bote() -> void:
	_timer -= 1
	if _timer > 0:
		return
	estado = "rasteja"
	_espera = BOTE_ESPERA


func _avistou(p: Node2D) -> bool:
	if p == null or _espera > 0:
		return false
	var dx := (p.position.x - position.x) * _patrulha.dir
	return dx > 0.0 and dx < AVISTA_X and absf(p.position.y - position.y) < AVISTA_Y


func derrota_inicio() -> int:
	return DERROTA if Sprites.has_art(ARTE) else -1


func _draw() -> void:
	var q := int(_t * 16.0 / 48.0) % 16
	if estado == "bote":
		q = Q_BOTE + clampi(int((BOTE_QUADROS - _timer) * 16.0 / BOTE_QUADROS), 0, 15)
	if derrotado:
		q = DERROTA + derrota_quadro
	var n := maxi(1, int(round(Sprites.art(ARTE).get_width() / QUADRO_W)))
	Sprites.draw_bicho(self, ARTE, q, n, PIVO, _patrulha.dir < 0)
