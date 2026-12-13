class_name PatrulhaGaviaozinho
extends RefCounted
## Patrulha do gaviaozinho: voa BAIXO e DEVAGAR de um lado para o outro dentro do alcance. Tem a
## vista CURTA e so para a frente: o pato tem de ficar no campo de visao por tempo_avistar quadros
## (sair da vista faz o "!" murchar). Avistou: comeca o preparo da investida.

const Solids := preload("res://scripts/nucleo/solids.gd")
## Campo de visao (a partir do meio do corpo): so para a frente, ate 'visao' px; na vertical vai
## do meio do pato ate VISAO_CIMA px acima e VISAO_BAIXO px abaixo do gaviao.
const VISAO_CIMA := 24.0
const VISAO_BAIXO := 40.0
const BALANCO := 1.0  # sobe e desce 1 px no voo (2 px tocava a cabeca do pato andando embaixo)

var _corpo: CorpoGaviaozinho
var _solidos: Callable
var _tocar_som: Callable


## solidos: () -> Array (Solids.snapshot da fase). tocar_som: (nome: String) -> void.
func _init(corpo: CorpoGaviaozinho, solidos: Callable, tocar_som: Callable) -> void:
	_corpo = corpo
	_solidos = solidos
	_tocar_som = tocar_som


func passo(p: Player) -> void:
	var corpo := _corpo
	if corpo.cooldown <= 0 and _ve(p):
		corpo.avistar += 1.0
	else:
		corpo.avistar = maxf(0.0, corpo.avistar - 0.5)
	# com o pato na vista quase para no ar (olhando); senao segue o trajeto
	var v := corpo.velocidade * (0.25 if corpo.avistar > 0.0 else 1.0)
	if _parede_a_frente(v):
		corpo.dir = -corpo.dir
	corpo.posicao = Vector2(corpo.posicao.x + corpo.dir * v, corpo.posicao.y)
	if corpo.posicao.x <= corpo.start_x - corpo.alcance:
		corpo.dir = 1
	elif corpo.posicao.x >= corpo.start_x + corpo.alcance:
		corpo.dir = -1
	# o balanco (e a volta a altura do voo) so anda se nao encostar em solido
	var alvo_y := corpo.cruise_y + sin(corpo.anim * 0.06) * BALANCO
	var py := Vector2(corpo.posicao.x, move_toward(corpo.posicao.y, alvo_y, 0.5))
	if corpo.livre(_solidos.call(), py):
		corpo.posicao = py
	if corpo.avistar >= corpo.tempo_avistar and p != null:
		_avistou(p)


func _avistou(p: Player) -> void:
	_corpo.state = "preparo"
	_corpo.timer = 0
	_corpo.dir = 1 if p.position.x >= _corpo.posicao.x else -1
	_tocar_som.call("screech")


## Parede logo a frente na altura do corpo. So conta se ele ja nao esta dentro de uma (posto
## dentro de um solido na cena, segue o trajeto para sair dele); o voo e o ataque nunca entram.
func _parede_a_frente(passo_px: float) -> bool:
	var snap: Array = _solidos.call()
	var m := _corpo.mascara_em(_corpo.posicao)
	if Solids.hits(snap, m):
		return false
	return Solids.hits(snap, Rect2(m.position + Vector2(_corpo.dir * maxf(1.0, ceilf(passo_px)), 0.0), m.size))


## O pato esta no campo de visao: a frente, perto e sem parede no meio.
func _ve(p: Player) -> bool:
	if p == null or p.corpo.player_state != "alive":
		return false
	var meio := p.position + Vector2(0.0, -8.0)
	var dx: float = (meio.x - _corpo.posicao.x) * _corpo.dir
	var dy: float = meio.y - _corpo.posicao.y
	if dx < 0.0 or dx > _corpo.visao or dy < -VISAO_CIMA or dy > VISAO_BAIXO:
		return false
	return Solids.line_clear(_solidos.call(), _corpo.posicao, meio, 2.0)
